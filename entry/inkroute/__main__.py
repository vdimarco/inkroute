"""python -m inkroute VOLUME OUT --weights reader-v3.pth [--z0 A --z1 B]          (python -m inkroute --help)"""
import argparse
import builtins
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import errno
import functools
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
CHUNK, TOWER = 88, 24                                                      # voxels of an output block; blocks on a side of one tower


def print(*what, file=None, **how):
    """As the usual print. But a log that cannot be written, on a full disk or a closed pipe, is no fault of a crop or of the output: told once, and on."""
    name = 'stderr' if file is sys.stderr else 'stdout'
    try:
        builtins.print(*what, file=getattr(sys, name), **how)
    except OSError as e:
        setattr(sys, name, open(os.devnull, 'w'))                          # else Python tries once more at the end, and the exit code becomes 120
        if name == 'stdout':
            print(f'NOTE: stdout cannot be written: {e}. The run goes on without this log; its DONE line is also in OUT/finished.jsonl.', file=sys.stderr, flush=True)


def arguments(argv=None):
    p = argparse.ArgumentParser(prog='python -m inkroute', description='Ink in 3D from a scan, one crop of at most 2.5 mm at a time. Run the same command again to go on after a stop.')
    p.add_argument('volume', help='OME-Zarr volume in a local folder')
    p.add_argument('out', help='folder for the ink volume (OME-Zarr, same shape and position as the scan)')
    p.add_argument('--weights', required=True, help='the weights file named in weights.json')
    for a in 'zyx':
        p.add_argument(f'--{a}0', type=int, default=0, help=f'first {a} to write')
        p.add_argument(f'--{a}1', type=int, default=None, help=f'end of {a}, not included (default: the end of the volume)')
    p.add_argument('--inside', action='store_true', help='read no voxel outside the range: only crops wholly inside it are used, so its rims are read less often and its outermost voxels may stay 0')
    p.add_argument('--voxel-um', type=float, default=None, help='voxel size, if the volume does not tell')
    p.add_argument('--level', default='0', help='level of the OME-Zarr volume')
    p.add_argument('--missing', choices=('fill', 'error'), default='fill', help='a block that the volume does not hold: "fill" (the default) takes it as empty, as Zarr does, and counts it; the organisers\' volumes leave out empty blocks, so use fill for them. "error" stops, and is only for a volume that stores every block')
    p.add_argument('--part', default='1/1', help='I/N: every N-th tower from the I-th on, to share the work between cards')
    p.add_argument('--device', default='cuda')
    p.add_argument('--readers', type=int, default=3, help='threads that read the scan ahead')
    p.add_argument('--writers', type=int, default=3, help='threads that write')
    p.add_argument('--streams', type=int, default=1, help='crops on the card at once, each on its own stream; the result is the same')
    p.add_argument('--cache-gb', type=float, default=6., help='memory for blocks of the scan')
    p.add_argument('--settings', default=None, help=argparse.SUPPRESS)
    p.add_argument('--profile', action='store_true', help='measure the time of each stage; slower')
    return p.parse_args(argv)


def code():
    h = hashlib.sha256()
    for f in sorted(HERE.glob('*.py')):
        h.update(f.name.encode()+b'\0'+f.read_bytes())
    return h.hexdigest()


def driver():
    """The NVIDIA driver's version line, or None where it cannot be read."""
    try:
        return Path('/proc/driver/nvidia/version').read_text().splitlines()[0].strip()
    except (OSError, IndexError):
        return None


def box_of(a, shape):
    out = []
    for n, axis in zip(shape, 'zyx'):
        lo, hi = getattr(a, axis+'0'), getattr(a, axis+'1')
        hi = n if hi is None else hi
        if not 0 <= lo < hi <= n:
            raise SystemExit(f'STOP: {axis} from {lo} to {hi} is not a range of this volume, which has {n}')
        out += [lo, hi]
    return out


def same_run(out, want):
    """True if this run was begun before. A folder that was begun with anything else is not touched."""
    f = out/'run.json'
    if f.exists():
        have = json.loads(f.read_text())['run']
        other = sorted(k for k in want if have.get(k) != want[k])
        if other:
            raise SystemExit(f'STOP: {out} was begun with another {", ".join(other)}. Choose a new folder.')
        return True
    if out.exists() and not all(p.match('.run.json.*.part') for p in out.iterdir()):                       # such a part is left by a kill in the first write
        raise SystemExit(f'STOP: {out} is not empty and holds no run of this program')
    return False


def towers(box, part):
    """[(y from, y to, x from, x to)] in blocks: columns of output, done one after the other, each from the lowest z to the highest."""
    i, n = (int(v) for v in part.split('/'))
    if not 1 <= i <= n:
        raise SystemExit(f'STOP: no such part: {part}')
    (y0, y1), (x0, x1) = ((box[k]//CHUNK, (box[k+1]-1)//CHUNK+1) for k in (2, 4))
    return [(y, min(y+TOWER, y1), x, min(x+TOWER, x1)) for y in range(y0, y1, TOWER) for x in range(x0, x1, TOWER)][i-1::n]


def unwritable(e):
    """The disk, not a crop: every tower would fail the same way."""
    print(f'STOP: the output cannot be written: {e}. No crop is at fault. Free space, repair the disk or check the rights of the folder, then run the same command '
          'again; every finished layer is kept.', file=sys.stderr, flush=True)
    return 5


def full_disk_is_5(run):
    """The same answer to a full disk before the first tower and after the last one."""
    @functools.wraps(run)
    def guarded(argv=None):
        from . import volume
        try:
            return run(argv)
        except OSError as e:
            if isinstance(e, volume.Unwritable) or e.errno in (errno.ENOSPC, errno.EDQUOT, errno.EROFS):     # these three only come from writing
                return unwritable(e)
            raise
    return guarded


class Stop:
    """The first Ctrl-C or TERM lets the crop at hand finish; what is complete is kept."""
    def __init__(self):
        self.asked = False
        for s in (signal.SIGINT, signal.SIGTERM):
            signal.signal(s, self)

    def __call__(self, *_):
        self.asked = True




def streams(on_a_card):
    """A context that puts the calling thread's work on its own CUDA stream, the same one every time; nothing on the CPU."""
    import contextlib
    import threading
    import torch
    if not on_a_card:
        return contextlib.nullcontext
    own = threading.local()

    def stream():
        if not hasattr(own, 'stream'):
            own.stream = torch.cuda.Stream()
        return torch.cuda.stream(own.stream)
    return stream


class Work:
    """What every tower needs."""
    def __init__(self, **k):
        self.__dict__.update(k)
        self.count, self.spent = dict(crops=0, read=0, blocks=0), dict(waiting_for_the_scan=0., on_the_card=0., adding_up=0.)
        self.now = None                                                    # the crop being read or answered


def main(argv=None):
    import torch
    from . import blend, network, route, volume
    a = arguments(argv)
    s = json.loads(Path(a.settings or HERE.parent/'settings.json').read_text())
    pin = json.loads((HERE.parent/'weights.json').read_text())
    route.check(s)
    scan = volume.Scan(a.volume, a.level, a.missing, int(a.cache_gb*(1 << 30)))
    if scan.closed:
        print('NOTE: this volume packs its blocks in shards in a way that this program cannot look into. Blocks left out inside a shard are read as empty and '
              'cannot be counted.', file=sys.stderr, flush=True)
    um, pitch_from = volume.pitch(scan, a.voxel_um)
    route.allowed((s['edge'],)*3, um)                                      # refuses the whole run if a crop were over 2.5 mm
    if not 7.5 <= um <= 10:
        print(f'WARNING: the reader was made for scans of 8 to 9 um; this one has {um}', file=sys.stderr)
    box, out = box_of(a, scan.shape), Path(a.out)
    if a.inside and not blend.fits(s['grids'], scan.shape, s['edge'], box):
        raise SystemExit(f'STOP: --inside: no crop of {s["edge"]} voxels a side lies wholly inside the range {box} (z, y, x), so nothing would be read. '
                         'Take at least 351 voxels a side, or leave out --inside.')
    want = dict(cudnn_deterministic=False, tf32_convolutions=True, tf32_matmul=False, missing=a.missing, volume=scan.path, level=scan.level, shape=list(scan.shape), micrometres=um, pitch_from=pitch_from, box=box, inside=a.inside, settings=s, weights=pin['sha256'], code=code(),
                chunk=CHUNK, tower=TOWER)
    begun = same_run(out, want)
    torch.manual_seed(0)                                                   # nothing here is random; fixed all the same
    # cuDNN chooses its algorithms as in the runs that measured the method. Its "deterministic" switch picks others; their last digits differ, and
    # where two layers answer nearly alike the thinning can then keep the other one. METHOD.md, "Near ties".
    torch.backends.cudnn.benchmark, torch.backends.cudnn.deterministic = False, False
    torch.backends.cudnn.allow_tf32, torch.backends.cuda.matmul.allow_tf32 = True, False   # as torch's defaults, set so that no environment changes them
    card = torch.cuda.get_device_name(0) if a.device.startswith('cuda') else 'none'
    net = network.load(a.weights, pin['sha256'], a.device)
    if not begun:
        volume.Ink.put(out/'run.json', json.dumps(dict(run=want, versions=dict(python=sys.version.split()[0], torch=torch.__version__, numpy=np.__version__, cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(), driver=driver(), card=card)), indent=1).encode())
    ink = volume.Ink(out, scan.shape, CHUNK, um, dict(values='0: no ink or not read; 255: ink', program=f'inkroute, code {want["code"][:12]}'))
    if a.profile and a.streams > 1:
        raise SystemExit('STOP: --profile measures one crop at a time; leave out --streams')
    if a.streams < 1:
        raise SystemExit('STOP: --streams must be 1 or more')
    clock, stop, t0 = route.Clock() if a.profile else route.quiet, Stop(), time.time()
    weight = torch.as_tensor(blend.whole(s['edge']), dtype=torch.float32, device=a.device)                 # the same whole numbers as in the sum of weights
    if card != 'none':
        x = torch.eye(3, device=a.device, dtype=torch.float64)            # libraries that load on first use do so here, not in two threads at once
        torch.linalg.det(x), torch.linalg.cross(x, x), torch.linalg.eigh(x.cpu())
        torch.cuda.synchronize()                                           # and the weights are ready before other streams use them
    with ThreadPoolExecutor(a.readers) as get, ThreadPoolExecutor(a.writers) as put, ThreadPoolExecutor(a.streams) as cards:
        w = Work(a=a, s=s, scan=scan, um=um, box=box, net=net, ink=ink, out=out, weight=weight, stop=stop, clock=clock, get=get, put=put, cards=cards, stream=streams(card != 'none'))
        failed = []
        for t in towers(box, a.part):
            try:
                finished = tower(t, w)
            except volume.Unwritable as e:
                return unwritable(e)
            except Exception as e:                                         # one crop that cannot be read or answered: note it, go on with the next tower
                failed.append(dict(tower=f'{t[0]}-{t[2]}', crop=w.now, error=f'{type(e).__name__}: {e}'))
                print(f'FAILED: tower {t[0]}-{t[2]}, the crop at z, y, x = {w.now}: {type(e).__name__}: {e}. Going on with the next tower.',
                      file=sys.stderr, flush=True)
                continue
            if not finished:
                print(f'STOPPED after {w.count["crops"]} crops. Run the same command again to go on.', flush=True)
                return 3
    if failed:
        print(f'STOP: {len(failed)} towers did not finish, each because of one crop:', *(f'  tower {f["tower"]}, crop {f["crop"]}: {f["error"]}' for f in failed),
              'Every finished layer is kept. Run the same command again to try them again; finished towers are skipped. A crop that fails every time: '
              'report the crop and the message. Out of card memory: run again with --streams 1.', sep='\n', file=sys.stderr, flush=True)
        return 4
    nothing = not (out/'crops_read').exists()                              # no crop gave an answer, in no start and no part
    if nothing and a.part == '1/1' and box == [v for n in scan.shape for v in (0, n)]:
        look = volume.Scan(a.volume, a.level, a.missing, 0)                # a whole scan. Truly empty, or too little in every crop?
        if any(look.there(k) and look.block(k).any() for k in np.ndindex(*(-(-n//c) for n, c in zip(look.shape, look.chunks)))):
            print(f'STOP: nothing of this scan was read, although it is not empty. In every crop of {s["edge"]} voxels a side fewer than '
                  f'{s["least_known"]:.0%} of the voxels are above 0, or no sheet was found. The output holds only 0, and here 0 means "not read", '
                  'not "no ink". A scan this small or this empty is not for this program.', file=sys.stderr, flush=True)
            return 6
    took, log = time.time()-t0, out/'finished.jsonl'
    if log.is_file() and log.read_bytes()[-1:] not in (b'', b'\n'):        # a line cut off by a full disk: it stays, alone on its line
        with log.open('a') as f:
            f.write('\n')
    rec = dict(part=a.part, streams=a.streams, went_on=begun, seconds=round(took, 1), **w.count, seconds_a_crop_read=round(took/max(w.count['read'], 1), 3), blocks_of_the_scan_read=scan.blocks_read, blocks_taken_as_empty=len(scan.absent), **{k: round(x, 2) for k, x in w.spent.items()})
    if a.profile:
        rec['stages'] = {k: round(x, 2) for k, x in clock.sum.items()}
    if card != 'none':
        rec['peak_mib'] = round(torch.cuda.max_memory_allocated()/2**20)
    with (out/'finished.jsonl').open('a') as f:
        f.write(json.dumps(rec)+'\n')
    print('DONE', json.dumps(rec), flush=True)
    if scan.absent:
        print(f'NOTE: {len(scan.absent)} blocks of the scan were not in the volume and were taken as empty (--missing fill), in this start of the run. '
              'The organisers\' volumes leave out empty blocks, so a high count is normal there. Check a copy against the source\'s listing before the first '
              'start.', file=sys.stderr, flush=True)
    if nothing:
        print('NOTE: no crop was read, and the output holds no score. Its 0 means "not read", not "no ink". That is right where the range, or this '
              '--part of it, holds next to nothing of the scan; otherwise check the range and the copy.', file=sys.stderr, flush=True)
    elif not any(out.glob('0/*/*/[0-9]*')):
        print('NOTE: crops were read, but the output holds no score above 0. Either no ink was found, or files of the output are gone: a restart does not '
              'check them.', file=sys.stderr, flush=True)
    return 0


def tower(t, w):
    """One column of blocks, from low z to high. Goes on at the first layer of blocks that is not marked as complete. False if it was stopped."""
    import torch
    from . import blend, route
    s, box, edge, mark = w.s, w.box, w.s['edge'], w.out/'progress'/f'{t[0]}-{t[2]}'
    first, last = box[0]//CHUNK, (box[1]-1)//CHUNK
    if mark.exists():
        try:
            n = int(mark.read_text())
            if first <= n <= last:                                         # any other number was written by no run of this range: no mark
                first = n+1
        except ValueError:                                                 # empty or damaged, as after a power cut: no mark
            pass
    if first > last:
        return True
    reach = [max(first*CHUNK, box[0]), box[1], max(t[0]*CHUNK, box[2]), min(t[1]*CHUNK, box[3]), max(t[2]*CHUNK, box[4]), min(t[3]*CHUNK, box[5])]
    crops = [c for c in blend.corners(s['grids'], w.scan.shape, edge, box, w.a.inside) if all(c[i] < reach[2*i+1] and c[i]+edge > reach[2*i] for i in range(3))]
    B = blend.Blocks(crops, edge, CHUNK, lambda k: first <= k[0] <= last and t[0] <= k[1] < t[1] and t[2] <= k[2] < t[3])
    writes, ahead, todo, waiting, marked = {}, deque(), iter(crops), {}, first-1
    for k in B.left:
        waiting[k[0]] = waiting.get(k[0], 0)+1

    def write(k, total, offsets):
        v = B.value(total, offsets)
        for i in range(3):                                                 # nothing outside the range asked for
            lo, hi = box[2*i]-k[i]*CHUNK, box[2*i+1]-k[i]*CHUNK
            if lo > 0:
                v.swapaxes(0, i)[:lo] = 0
            if hi < CHUNK:
                v.swapaxes(0, i)[hi:] = 0
        w.ink.block(k, v)

    def settle():
        """Mark every layer whose blocks are all on disk, in order."""
        nonlocal marked
        while marked < last and not waiting.get(marked+1):
            for job in writes.pop(marked+1, []):
                job.result()
            marked += 1
            w.ink.put(mark, str(marked).encode())

    def look_ahead():
        while len(ahead) < 2*w.a.readers and (c := next(todo, None)) is not None:
            ahead.append((c, w.get.submit(w.scan.crop, c, edge)))

    def answer(c, cube):
        """One crop on the card, on this thread's own stream. Whole numbers, weight times answer, or None."""
        if np.count_nonzero(cube)/cube.size < s['least_known']:
            return None
        with w.stream():
            v = route.run(torch.as_tensor(cube, device=w.a.device), w.um, w.net, s, w.clock)
            return None if v is None else (v*w.weight+.5).to(torch.int32).cpu().numpy().view('u4')

    def feed():
        """Keep as many crops on the card as there are streams, in the order of the list."""
        while len(busy) < w.a.streams and ahead:
            t1 = time.perf_counter()
            c, job = ahead.popleft()
            w.now = c
            cube = job.result()
            w.spent['waiting_for_the_scan'] += time.perf_counter()-t1
            busy.append((c, w.cards.submit(answer, c, cube)))
            look_ahead()
    busy = deque()
    look_ahead()
    feed()
    while busy:
        if w.stop.asked:
            for _, job in (*ahead, *busy):
                job.cancel()
            settle()
            return False
        t2 = time.perf_counter()
        c, job = busy.popleft()
        w.now = c
        part = job.result()
        if part is not None:
            if not w.count['read']:                                        # before any layer with this crop is marked: a later start must know
                w.ink.put(w.out/'crops_read', b'At least one crop of the scan was read, in this start or in an earlier one.\n')
            w.count['read'] += 1
        t3 = time.perf_counter()
        feed()
        for k, total, offsets in B.add(c, part):
            writes.setdefault(k[0], []).append(w.put.submit(write, k, total, offsets))
            waiting[k[0]] -= 1
            w.count['blocks'] += 1
        settle()
        w.count['crops'] += 1
        w.spent['on_the_card'] += t3-t2
        w.spent['adding_up'] += time.perf_counter()-t3
        if w.count['crops'] % 100 == 0:
            print(f'tower {t[0]}-{t[2]}: crop {w.count["crops"]}, z {c[0]}, read {w.count["read"]}', flush=True)
    settle()
    return True


main = full_disk_is_5(main)


if __name__ == '__main__':
    raise SystemExit(main())
