"""Which voxels did a run read? Writes a second volume beside the ink:     python was_read.py INK.zarr MASK.zarr          (python was_read.py --help)

In the ink volume 0 has several meanings. MASK.zarr has the same shape, the same blocks and the same voxel size, and tells the first of them apart:

  0   not read: outside the range of the run, not finished yet, or in no crop that held enough of the scan
  1   read, but the scan itself holds 0 here (masked, empty, or a block that is not in the copy). A score here is only carried over from beside it
  2   read. If the ink is 0 here, that is the program's answer

What it cannot tell: whether a 0 at a place with 2 means no ink or was set aside by the filter. Nor does it say where the written side was found
and where one was taken by default. The run does not keep either.

It needs no card. It reads the scan once more, so the scan must still be at the path that the run used, or give --scan. Nothing in INK.zarr is changed."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

import look
from inkroute import blend, volume

NOT_READ, NOTHING_IN_THE_SCAN, READ = 0, 1, 2
MEANING = '0: not read; 1: read, but the scan holds 0 here; 2: read, a score of 0 is an answer (no ink, or set aside by the filter)'


class Crops:
    """Which crops held enough of the scan to be read. The scan is counted in small cubes that all crops are made of, each only once."""
    def __init__(self, scan, settings):
        self.scan, self.edge, self.least, self.grids = scan, settings['edge'], settings['least_known'], settings['grids']
        self.side = math.gcd(self.edge, *(int(v) for g in self.grids for v in (*g['origin'], *g['step'])))
        self.cubes, self.known = {}, {}

    def count(self, lo):
        if lo not in self.cubes:
            self.cubes[lo] = int(np.count_nonzero(self.scan.crop(lo, self.side)))
        return self.cubes[lo]

    def read(self, corner):
        """The program's own test: under 5% of voxels above 0, and the crop is left out."""
        if corner not in self.known:
            n = self.edge//self.side
            total = sum(self.count(tuple(c+self.side*i for c, i in zip(corner, d))) for d in np.ndindex(n, n, n))
            self.known[corner] = total/self.edge**3 >= self.least
        return self.known[corner]


def crop_check(said, towers):
    """The finished.jsonl record to check crop counts against, or None.

    One run in one go on one tower, or exactly that plus a second run that
    read 0 crops (the same command run again after it had finished). No
    other shape is accepted.
    """
    if towers != 1 or not said or said[0].get('went_on') is not False or said[0].get('part') != '1/1':
        return None
    if len(said) == 1:
        return said[0]
    if (len(said) == 2 and said[1].get('read') == 0 and said[1].get('went_on') is True
            and said[1].get('part') == '1/1'):
        return said[0]
    return None


def done(f):
    """The DONE lines of the run. One that was cut off, by a full disk or a power cut, is left out, and that is told."""
    said = []
    for q in f.read_text().splitlines() if f.is_file() else []:
        try:
            said.append(json.loads(q))
        except ValueError:
            print(f'NOTE: a line of {f} is cut off and is left out here.')
    return said


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ink', help='folder written by inkroute')
    p.add_argument('mask', type=Path, help='folder to write; it must not exist')
    p.add_argument('--scan', help='the scan that was read, if it is no longer at the path of the run')
    a = p.parse_args(argv)
    if not (Path(a.ink)/'run.json').is_file() or not (Path(a.ink)/'progress').is_dir():
        raise SystemExit(f'STOP: {a.ink} holds no run.json or no folder "progress". Without them nobody can say what was read.')
    if a.mask.exists():
        raise SystemExit(f'STOP: {a.mask} exists')
    ink, run = look.Ink(a.ink), json.loads((Path(a.ink)/'run.json').read_text())['run']
    scan = look.volume(a.scan or run['volume'], run['level'])
    if tuple(scan.shape) != tuple(run['shape']):
        raise SystemExit(f'STOP: this scan has the shape {tuple(scan.shape)}; the run read one with {tuple(run["shape"])}')
    box, C, edge, crops = run['box'], run['chunk'], run['settings']['edge'], Crops(scan, run['settings'])
    weights = blend.Blocks([], edge, C, None)
    out = volume.Ink(a.mask, scan.shape, C, run['micrometres'], {})
    about = json.loads((a.mask/'.zattrs').read_text())
    about.pop('ink')
    about['multiscales'][0]['name'], about['was_read'] = 'was read', dict(values=MEANING, ink=Path(a.ink).name)

    sums, zeros, used = np.zeros(3, int), 0, set()
    for k in np.ndindex(*(((box[2*i+1]-1)//C+1-box[2*i]//C) for i in range(3))):
        k = tuple(n+box[2*i]//C for i, n in enumerate(k))
        lo, hi = [max(n*C, box[2*i]) for i, n in enumerate(k)], [min(n*C+C, box[2*i+1]) for i, n in enumerate(k)]
        here = tuple(slice(p-n*C, q-n*C) for n, p, q in zip(k, lo, hi))    # the part of the block that the run was asked for
        size = int(np.prod([q-p for p, q in zip(lo, hi)]))
        if k[0] > ink.last[k[1], k[2]]:
            sums[NOT_READ] += size
            continue
        near = blend.corners(crops.grids, scan.shape, edge, [v for pair in zip(lo, hi) for v in pair])
        if run['inside']:
            near = [c for c in near if all(box[2*i] <= c[i] and c[i]+edge <= box[2*i+1] for i in range(3))]
        near = [c for c in near if crops.read(c)]
        used.update(near)
        m = np.zeros((C,)*3, 'u1')
        if near:
            enough = weights.masses(tuple(sorted(tuple(c-n*C for c, n in zip(q, k)) for q in near))) >= blend.LEAST
            grey = scan.crop([n*C for n in k], C)
            m[here] = np.where(enough, np.where(grey > 0, READ, NOTHING_IN_THE_SCAN), NOT_READ)[here]
        score = ink.scan.crop([n*C for n in k], C)
        if (score[here][m[here] == NOT_READ] > 0).any():
            raise SystemExit(f'STOP: block {k} of {a.ink} has scores where this scan gives nothing to read. It is not the scan of that run, or its copy has '
                             f'changed since. {a.mask} is not finished; delete it.')
        sums += np.bincount(m[here].ravel(), minlength=3)
        zeros += int((score[here][m[here] == READ] == 0).sum())
        out.block(k, m)
    print(f'WROTE {a.mask}: {MEANING}')
    print(f'Of the {sums.sum():,} voxels asked for: {sums[NOT_READ]/sums.sum():.1%} not read, {sums[NOTHING_IN_THE_SCAN]/sums.sum():.1%} read where the scan holds 0, '
          f'{sums[READ]/sums.sum():.1%} read; of these last, {zeros/max(sums[READ], 1):.1%} have the score 0.')
    said = done(Path(a.ink)/'finished.jsonl')
    towers = np.prod([-(-((box[2*i+1]-1)//C+1-box[2*i]//C)//run['tower']) for i in (1, 2)])
    checked = crop_check(said, towers)
    if checked is not None:
        silent = len(used)-checked['read']
        if silent < 0:
            raise SystemExit(f'STOP: the run read {checked['read']} crops, and in this scan only {len(used)} hold enough to be read. It is not the scan of that run, '
                             f'or its copy has changed since. Do not use {a.mask}; delete it.')
        print(f'CHECKED: the run read {checked['read']} crops, and so says this mask.' if not silent else
              f'NOTE: this mask counts {len(used)} crops as read and the run {checked['read']}. In a crop where no sheet is found the run gives no answer; '
              'the mask cannot see that and calls it read.')
    else:
        print('NOT CHECKED against the number of crops in finished.jsonl: that is only possible for a run in one go, on one tower.')
    out.put(a.mask/'.zattrs', json.dumps(about, indent=1).encode())          # last: a mask without this mark is not finished
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
