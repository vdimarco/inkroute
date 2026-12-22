"""Copy one small box of a public scroll scan to this computer, so that inkroute can read it.

    python get_box.py ADDRESS FOLDER --box Z0 Z1 Y0 Y1 X0 X1          says how much it would download, and stops
    python get_box.py ADDRESS FOLDER --box Z0 Z1 Y0 Y1 X0 X1 --go     says it again, then downloads

ADDRESS is a scan in the Vesuvius Challenge's open data, s3://vesuvius-challenge-open-data/SCROLL/volumes/NAME.zarr or the same place as https.
Nothing else is accepted. The copy goes to FOLDER/NAME.zarr; the name stays because it holds the voxel size. Only full resolution (level 0).

A scan is stored in blocks, and empty blocks are left out. Only the answer "not found" (404) makes a block empty here. Any other fault stops the
program. Every block is checked by its size and by the MD5 that the bucket gives for it. After a stop, run the same command again: blocks that are
here and right are kept, the rest is fetched. The file 0/.zarray is written last, so inkroute cannot open a copy that is not finished.

Python 3.12, no other package."""
import argparse
import hashlib
import http.client
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import time
import urllib.error
import urllib.request

NAME = 'vesuvius-challenge-open-data'
BUCKET = f'https://{NAME}.s3.us-east-1.amazonaws.com'
FORMS = (f's3://{NAME}/', f'{BUCKET}/', f'https://{NAME}.s3.amazonaws.com/')
MOST = 2000                                                                # blocks; for more, rclone is the better tool
REACH = 263                                                                # voxels that a crop of inkroute reaches past the range without --inside
TRIES, WAIT = 4, 2.                                                        # for a busy server or a lost connection; seconds, doubled each time


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None                                                        # an answer from another address is not taken


WEB = urllib.request.build_opener(NoRedirect)


def scan_path(address):
    """SCROLL/.../NAME.zarr of an address in the bucket. Everything else is refused."""
    start = next((f for f in FORMS if address.startswith(f)), None)
    path = address[len(start):].rstrip('/') if start else ''
    if not re.fullmatch(r'(?:[A-Za-z0-9_-][A-Za-z0-9._-]*/)+[A-Za-z0-9_-][A-Za-z0-9._-]*\.zarr', path):
        raise SystemExit(f'STOP: {address} is not a scan in the open data of the Vesuvius Challenge. Expected {FORMS[0]}SCROLL/volumes/NAME.zarr')
    return path


def ask(method, path, etag=None):
    """(headers, body) of one object, or None if the bucket says "not found". A busy server or a lost connection is tried again a few times;
    every other answer, and one that stays, stops the program. No fault is ever taken as an empty block."""
    for n in range(TRIES):
        try:
            with WEB.open(urllib.request.Request(f'{BUCKET}/{path}', method=method), timeout=60) as r:
                if r.status != 200:
                    raise SystemExit(f'STOP: the bucket answered {r.status} for {path}. Nothing was taken as empty.')
                body = r.read()
                size = r.headers.get('Content-Length')
                if size is None:
                    raise SystemExit(f'STOP: the bucket gave no size for {path}. Nothing was taken as empty.')
                tag = r.headers.get('ETag', '').strip('"')
                if method == 'GET' and etag is not None and tag != etag:
                    raise SystemExit(f'STOP: {path} changed in the bucket while this program ran. Run the same command again.')
                if method == 'GET' and (len(body) != int(size) or re.fullmatch('[0-9a-f]{32}', tag) and hashlib.md5(body).hexdigest() != tag):
                    raise OSError('the block arrived broken: its size or its MD5 is not the one the bucket gives')
                return int(size), tag, body
        except urllib.error.HTTPError as e:
            e.close()
            if e.code == 404:
                return None
            fault = f'the bucket answered {e.code} {e.reason}'
            if e.code < 500 and e.code != 429:
                break
        except (OSError, http.client.HTTPException) as e:                  # no network, no such host, time out, connection cut, broken block
            fault = str(getattr(e, 'reason', e)) or type(e).__name__
        if n < TRIES-1:
            time.sleep(WAIT*2**n)
    raise SystemExit(f'STOP: {path}: {fault}. Nothing was taken as empty. What has arrived is kept; run the same command again to go on.')


def described(path):
    """The scan's description files, and the shape and block edge at level 0. Refuses a layout that is not the organisers' usual one."""
    files = {name: ask('GET', f'{path}/{name}') for name in ('0/.zarray', '.zattrs', '.zgroup')}
    if files['0/.zarray'] is None:
        raise SystemExit(f'STOP: there is no scan at {path}: 0/.zarray is not found. Check the address.')
    files = {k: v[2] for k, v in files.items() if v is not None}
    try:
        a = json.loads(files['0/.zarray'])
        shape, chunks = [int(n) for n in a['shape']], [int(n) for n in a['chunks']]
        usual = (len(shape) == len(chunks) == 3 and min(shape+chunks) > 0 and a['zarr_format'] == 2 and a['dtype'] == '|u1' and a['order'] == 'C'
                 and a.get('dimension_separator') == '/' and a['fill_value'] == 0 and a['compressor'] is None and not a.get('filters'))
    except (ValueError, KeyError, TypeError):
        usual = False
    if not usual:
        raise SystemExit(f'STOP: {path} is not stored as this program expects: Zarr 2, 8 bits, three axes, blocks without compression, 0 for empty.')
    return files, shape, chunks


def blocks(box, shape, chunks, around):
    """Names z/y/x of all blocks that the box touches; around: also those that crops of inkroute reach without --inside."""
    lo, hi = box[::2], box[1::2]
    if any(not 0 <= a < b <= n for a, b, n in zip(lo, hi, shape)):
        raise SystemExit(f'STOP: the box {box} does not lie inside the scan, which has {shape} voxels in z, y, x.')
    if around:
        lo, hi = [max(a-REACH, 0) for a in lo], [min(b+REACH, n) for b, n in zip(hi, shape)]
    ranges = [range(a//c, (b-1)//c+1) for a, b, c in zip(lo, hi, chunks)]
    count = len(ranges[0])*len(ranges[1])*len(ranges[2])
    if count > MOST:
        raise SystemExit(f'STOP: this box touches {count} blocks. This program is for small boxes, at most {MOST} blocks; use rclone for more.')
    return ['/'.join(map(str, k)) for k in itertools.product(*ranges)]


def right(file, size, etag):
    """Is this block here, and the same as in the bucket?"""
    return file.is_file() and file.stat().st_size == size and hashlib.md5(file.read_bytes()).hexdigest() == etag


def put(file, body):
    """Write under another name first: a stop never leaves half a block under the block's own name."""
    file.parent.mkdir(parents=True, exist_ok=True)
    part = file.with_name(file.name+'.part')
    part.write_bytes(body)
    os.replace(part, file)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('address')
    p.add_argument('folder', type=Path)
    p.add_argument('--box', type=int, nargs=6, required=True, metavar=('Z0', 'Z1', 'Y0', 'Y1', 'X0', 'X1'), help='in voxels; the upper ends are not included')
    p.add_argument('--around', action='store_true', help=f'also the blocks up to {REACH} voxels outside the box, for a run of inkroute without --inside')
    p.add_argument('--slow', type=float, metavar='MB', help='at most this many MB a second, on average')
    p.add_argument('--go', action='store_true', help='download; without it the program only says how much it would be')
    a = p.parse_args(argv)
    if a.slow is not None and not a.slow > 0:
        raise SystemExit('STOP: --slow must be greater than 0')
    path = scan_path(a.address)
    root = a.folder/path.rsplit('/', 1)[1]
    files, shape, chunks = described(path)
    names = blocks(a.box, shape, chunks, a.around)
    full = chunks[0]*chunks[1]*chunks[2]
    if (root/'0/.zarray').is_file() and (root/'0/.zarray').read_bytes() != files['0/.zarray']:
        raise SystemExit(f'STOP: {root} holds another scan, or an older state of this one. Choose another folder.')

    print(f'{path}\nasking the bucket for the sizes of {len(names)} blocks ...', flush=True)
    empty, have, need, broken = [], [], {}, 0
    for k in names:
        file, found = root/'0'/k, ask('HEAD', f'{path}/0/{k}')
        if found is None:
            if file.exists():
                raise SystemExit(f'STOP: {file} is here, but the bucket has no such block. It did not come from this scan. Choose another folder.')
            empty.append(k)
            continue
        size, etag, _ = found
        if size != full or not re.fullmatch('[0-9a-f]{32}', etag):
            raise SystemExit(f'STOP: block {k} has {size} bytes in the bucket and the mark "{etag}"; expected {full} bytes and an MD5. It cannot be checked.')
        if right(file, size, etag):
            have.append(k)
        else:
            broken += file.exists()
            need[k] = etag
    total = len(need)*full
    print(f'TO DOWNLOAD: {total/1e6:.1f} MB in {len(need)} blocks. Already here and right: {len(have)}. Empty, not in the bucket: {len(empty)}.', flush=True)
    if broken:
        print(f'{broken} blocks here are broken or of another state; they are fetched again.')
    if not a.go:
        print('Nothing was downloaded. Add --go to the same command to download.')
        return
    there = a.folder.absolute()
    while not there.exists():
        there = there.parent
    if shutil.disk_usage(there).free < total+100e6:
        raise SystemExit(f'STOP: not enough room on the disk of {there} for {total/1e6:.1f} MB.')

    done, begin, said = 0, time.monotonic(), time.monotonic()
    if need:
        (root/'0/.zarray').unlink(missing_ok=True)                         # not finished: inkroute must not take a missing block for an empty one
    for k, etag in need.items():
        got = ask('GET', f'{path}/0/{k}', etag)
        if got is None:
            raise SystemExit(f'STOP: block {k} was in the bucket a moment ago and is not found now. It is not taken as empty. Run the same command again.')
        put(root/'0'/k, got[2])
        done += len(got[2])
        if a.slow:
            time.sleep(max(0., done/(a.slow*1e6)-(time.monotonic()-begin)))
        if time.monotonic()-said > 5:
            said = time.monotonic()
            print(f'{done/1e6:.1f} of {total/1e6:.1f} MB', flush=True)
    for name in ('.zgroup', '.zattrs', '0/.zarray'):                       # 0/.zarray last
        if name in files:
            put(root/name, files[name])
    print(f'DONE: {root} holds the {len(have)+len(need)} blocks of this box, each with the size and MD5 of the bucket; {len(empty)} are empty there.')
    print('What lies outside the box is not here, and inkroute would read it as empty. So give it this box'
          + ('' if a.around else ' and --inside')+':\n  python -m inkroute '
          + f'{root} INK.zarr --weights reader-v3.pth '+' '.join(f'--{n} {v}' for n, v in zip(('z0', 'z1', 'y0', 'y1', 'x0', 'x1'), a.box))
          + ('' if a.around else ' --inside'))


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        raise SystemExit('STOPPED. What has arrived is kept; run the same command again to go on.') from None
