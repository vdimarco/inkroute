"""Ink scores on a surface, as a flat picture:     python look.py INK.zarr SEGMENT.tifxyz OUT.tif          (python look.py --help)

INK.zarr is a volume written by inkroute. SEGMENT.tifxyz is a folder with x.tif, y.tif, z.tif and meta.json, the community's format for a surface.
OUT.tif has one pixel for one voxel of the ink volume, 8 bits with a colour table. What its values mean:

  0        black    no surface here: an invalid point of the segment
  1        blue     not read, for certain: outside the volume, outside the range of the run, or not finished yet
  2        brown    the whole block of the ink volume holds no score. Most likely not read; the files do not say
  3 - 255  grey     the score, 0 to 255 as in the volume. Scores under 3 are shown as 3

A dark pixel is not proof of "no ink". Where a block holds scores, a 0 in it can mean no ink, a place set aside by the filter, or a place that was not
read. inkroute stores all three as 0, and nothing in its files tells them apart."""
import argparse
import json
import os
from pathlib import Path
import struct

import numpy as np

from inkroute.volume import Scan

TILE, KEEP, WIDEST = 128, 512 << 20, 400                                   # pixels worked on at once; bytes of blocks kept in memory; largest cube read
WHY = ('read', 'outside the volume', 'outside the range of the run', 'not finished')
COLOURS = {0: (0, 0, 0), 1: (30, 60, 160), 2: (120, 75, 20)}
MEANING = '0 no surface; 1 not read; 2 no score in the whole block, most likely not read; 3-255 ink score (3: 3 or less). A low score is not proof of no ink.'


# ---- the segment

def tiff(path):
    """A TIFF of one channel without compression, in strips or tiles: what the community's tools write for x, y and z."""
    if not Path(path).is_file():
        raise SystemExit(f'STOP: {path} is not there. A segment is a folder with x.tif, y.tif, z.tif and meta.json')
    try:
        return decoded(path, Path(path).read_bytes())
    except (struct.error, KeyError, IndexError, TypeError, ValueError):
        raise SystemExit(f'STOP: {path} cannot be read: it is damaged, cut off, or holds a kind of number that this program does not know') from None


def decoded(path, b):
    e = {b'II*\0': '<', b'MM\0*': '>'}.get(b[:4])
    if e is None:
        raise SystemExit(f'STOP: {path} is not a plain TIFF')
    start, tag = struct.unpack_from(e+'I', b, 4)[0], {}
    for i in range(struct.unpack_from(e+'H', b, start)[0]):
        at = start+2+12*i
        t, kind, n = struct.unpack_from(e+'HHI', b, at)
        if kind in (3, 4):                                                 # whole numbers of 16 or 32 bits; the others are not needed
            form = f'{e}{n}{"H" if kind == 3 else "I"}'
            tag[t] = struct.unpack_from(form, b, at+8 if struct.calcsize(form) <= 4 else struct.unpack_from(e+'I', b, at+8)[0])
    one = {t: v[0] for t, v in tag.items()}
    if one.get(259, 1) != 1 or one.get(277, 1) != 1:
        raise SystemExit(f'STOP: {path} is compressed or has several channels. Save it again without compression, for example: tiffcp -c none IN OUT')
    w, h, dtype = one[256], one[257], np.dtype(f'{e}{"?uif"[one.get(339, 1)]}{one[258]//8}')
    tiled = 322 in one
    tw, th, offsets, sizes = (one[322], one[323], tag[324], tag[325]) if tiled else (w, min(one.get(278, h), h), tag[273], tag[279])
    out, across = np.empty((h, w), 'f4'), -(-w//tw)
    missing = f'STOP: a strip or tile of {path} is missing or shorter than its header says, so the file was not read'
    if not len(offsets) == len(sizes) == -(-h//th)*across:
        raise SystemExit(missing)
    for i, at in enumerate(offsets):
        y, x = i//across*th, i % across*tw
        rows = th if tiled else min(th, h-y)
        if sizes[i] < rows*tw*dtype.itemsize:
            raise SystemExit(missing)
        part = np.frombuffer(b, dtype, rows*tw, at).reshape(rows, tw)[:h-y, :w-x]
        out[y:y+len(part), x:x+part.shape[1]] = part
    return out


def segment(folder, factor=1., origin=(0, 0, 0)):
    """The grid of points as z, y, x in voxels of the ink volume, NaN where invalid, and the grid steps for one pixel down and one to the right.
    factor: how many voxels of the segment's scan make one voxel of the ink volume. origin: where the ink volume begins, in the segment's voxels."""
    folder, meta = Path(folder), Path(folder)/'meta.json'
    if not meta.is_file():
        raise SystemExit(f'STOP: {meta} is not there. A segment is a folder with x.tif, y.tif, z.tif and meta.json')
    try:
        sx, sy = map(float, json.loads(meta.read_text())['scale'])         # grid points for one voxel, across and down
    except (KeyError, TypeError, ValueError):
        raise SystemExit(f'STOP: {meta} is damaged or does not give the scale as two numbers') from None
    parts = [tiff(folder/f'{a}.tif') for a in 'zyx']
    if len({q.shape for q in parts}) > 1:
        raise SystemExit(f'STOP: z.tif, y.tif and x.tif in {folder} differ in size: {", ".join(str(q.shape) for q in parts)}')
    grid = np.stack(parts, -1)
    if min(sx, sy) <= 0 or min(grid.shape[:2]) < 2:
        raise SystemExit(f'STOP: {folder} has the scale {sx}, {sy} and a grid of {grid.shape[:2]} points; that is not a surface')
    grid[~(np.isfinite(grid) & (grid > 0)).all(-1)] = np.nan               # the format marks an invalid point with -1, -1, -1
    if (folder/'mask.tif').exists():
        print('NOTE: this segment has a mask.tif. It is not used here, so more of the surface may be shown than in other programs.')
    # Voxel i of a coarser level covers voxels i*factor to (i+1)*factor-1 of the full one, so the centres are moved by half a voxel.
    return (grid-np.array(origin, 'f4')+.5)/np.float32(factor)-np.float32(.5), (sy*factor, sx*factor)


def place(grid, r, c):
    """Points and normals, z, y, x, at rows r and columns c of the grid, which may lie between its points. NaN where there is no surface."""
    h, w = grid.shape[:2]
    i, j = np.clip(r.astype(int), 0, h-2), np.clip(c.astype(int), 0, w-2)
    a, b = (r-i)[:, None], (c-j)[:, None]
    p, q, s, t = (grid[i+k, j+m].astype('f8') for k in (0, 1) for m in (0, 1))
    at = (1-a)*((1-b)*p+b*q)+a*((1-b)*s+b*t)
    right, down = (1-a)*(q-p)+a*(t-s), (1-b)*(s-p)+b*(t-q)
    n = np.cross(down, right)                                              # right x down in the order x, y, z: away from who looks at the picture
    with np.errstate(invalid='ignore', divide='ignore'):
        n /= np.linalg.norm(n, axis=1, keepdims=True)
    at[(r > h-1) | (c > w-1)] = np.nan
    return at, n


# ---- the volumes

def volume(path, level):
    """The package's own reader. A wrong path is told in one line."""
    if '://' not in str(path) and not any((Path(path)/level/n).is_file() for n in ('.zarray', 'zarr.json')):
        raise SystemExit(f'STOP: {path} holds no Zarr volume at level {level}: there is no {level}/.zarray or {level}/zarr.json')
    return Scan(path, level, keep=KEEP)


def values(scan, q):
    """The volume at points q (z, y, x), linear between voxels, 0 beyond its edge. Only the blocks around the points are read."""
    low = np.floor(q).astype(int)
    lo = low.min(0)
    size = int((low.max(0)+2-lo).max())
    if size > WIDEST and len(q) > 1:                                       # a jump in the segment: never one huge cube
        return np.concatenate([values(scan, part) for part in np.array_split(q, 2)])
    cube, f, i, out = scan.crop(lo, size).ravel(), q-low, low-lo, np.zeros(len(q))
    for d in np.ndindex(2, 2, 2):
        k = i+d
        out += np.where(d, f, 1-f).prod(1)*cube[(k[:, 0]*size+k[:, 1])*size+k[:, 2]]
    return out


class Ink:
    """An ink volume, and what its run says about which voxels were read."""
    def __init__(self, path):
        path = Path(path)
        self.scan = volume(path, '0')
        self.shape, self.chunk = np.array(self.scan.shape), self.scan.chunks[0]
        run = json.loads((path/'run.json').read_text())['run'] if (path/'run.json').exists() else {}
        if not run:
            print('NOTE: no run.json beside this volume. Which range was read is not known, so "not read" is shown only outside the volume.')
        self.level, box = run.get('level', '0'), run.get('box', [v for n in self.shape for v in (0, n)])
        self.lo, self.hi = np.array(box[::2]), np.array(box[1::2])
        if run.get('inside'):                                              # only crops wholly inside the range: its rim may be in none of them
            edge, grids = run['settings']['edge'], [(np.array(g['origin']), np.array(g['step'])) for g in run['settings']['grids']]
            self.lo, self.hi = (np.min([o-(o-self.lo)//s*s for o, s in grids], 0), np.max([o+(self.hi-edge-o)//s*s+edge for o, s in grids], 0))
        blocks = -(-self.shape//self.chunk)
        self.last = np.full(blocks[1:], blocks[0])                         # the last finished layer of blocks at every place in y, x
        if run and (path/'progress').is_dir():
            self.last[:] = -1
            for f in (path/'progress').glob('[0-9]*-*'):                   # one file for each tower: the number of its last finished layer
                y, x = map(int, f.name.split('-'))
                n = f.read_text().strip()
                self.last[y:y+run['tower'], x:x+run['tower']] = int(n) if n.lstrip('-').isdigit() else -1
        elif run:
            print('NOTE: no folder "progress" beside this volume. If the run was not finished, the missing part is not shown as "not read".')

    def why(self, q):
        """For every point the number of its reason in WHY, 0 if all voxels that its score is mixed from were read or may have been.
        A share of a voxel below 1/256 does not count: places are 32-bit numbers, and 87 may come as 87.001."""
        low, high, out = np.floor(q+1/256).astype(int), np.ceil(q-1/256).astype(int), np.zeros(len(q), int)
        for d in np.ndindex(2, 2, 2):
            k = np.clip(np.where(d, high, low), 0, self.shape-1)//self.chunk
            out[k[:, 0] > self.last[k[:, 1], k[:, 2]]] = 3
        out[((low < self.lo) | (high >= self.hi)).any(1)] = 2
        out[((low < 0) | (high >= self.shape)).any(1)] = 1
        return out

    def stored(self, q):
        """Is the block of each point stored? inkroute leaves out a block that holds only 0."""
        k, back = np.unique(np.rint(q).astype(int)//self.chunk, axis=0, return_inverse=True)
        return np.array([self.scan.there(tuple(map(int, b))) for b in k], bool)[back.ravel()]


def slab(scan, why, p, n, half):
    """Values at -half to half voxels along the normals n of the points p, and the reason (see WHY) at each. One row for each depth."""
    q = p+np.arange(-half, half+1)[:, None, None]*n
    w = why(q.reshape(-1, 3))
    v = np.zeros(len(w))
    if (w == 0).any():
        v[w == 0] = values(scan, q.reshape(-1, 3)[w == 0])
    return v.reshape(q.shape[:2]), w.reshape(q.shape[:2])


def across(v, w, largest=False):
    """One value for each point: the mean over the depths that were read, or the largest."""
    return v.max(0) if largest else v.sum(0)/np.maximum((w == 0).sum(0), 1)


# ---- the picture

class Picture:
    """An 8-bit TIFF without compression, written from top to bottom. No file is begun before the first rows are there."""
    def __init__(self, path, shape, colours=None, note=''):
        self.path, self.part = Path(path), Path(f'{path}.part')
        if self.path.exists():
            raise SystemExit(f'STOP: {path} exists')
        if not self.path.parent.is_dir():
            raise SystemExit(f'STOP: there is no folder {self.path.parent} to write {self.path.name} in')
        text, table = note.encode()+b'\0', b''
        if colours:
            table = (np.array([colours.get(i, (i,)*3) for i in range(256)]).T*257).astype('<u2').tobytes()      # all reds, greens, blues
        tags, after = 10+bool(colours), 8+2+12*(10+bool(colours))+4
        data = after+len(text)+len(text) % 2+len(table)
        if data+shape[0]*shape[1] >= 1 << 32:
            raise SystemExit(f'STOP: {shape[0]} x {shape[1]} pixels are too many for one TIFF; use --crop')
        rows = [(256, 4, 1, shape[1]), (257, 4, 1, shape[0]), (258, 3, 1, 8), (259, 3, 1, 1), (262, 3, 1, 3 if colours else 1), (270, 2, len(text), after),
                (273, 4, 1, data), (277, 3, 1, 1), (278, 4, 1, shape[0]), (279, 4, 1, shape[0]*shape[1])]+[(320, 3, 768, data-len(table))]*bool(colours)
        self.file, self.head = None, struct.pack('<2sHIH', b'II', 42, 8, tags)+b''.join(struct.pack('<HHII', *r) for r in rows)+bytes(4)+text+bytes(len(text) % 2)+table

    def add(self, rows):
        if self.file is None:
            self.file = open(self.part, 'wb')
            self.file.write(self.head)
        self.file.write(rows.tobytes())

    def close(self):
        self.file.close()
        os.replace(self.part, self.path)


def arguments(argv=None):
    p = argparse.ArgumentParser(description='Ink scores of a volume written by inkroute, on a segment in tifxyz format, as a flat TIFF.')
    p.add_argument('ink', help='folder written by inkroute')
    p.add_argument('segment', help='folder with x.tif, y.tif, z.tif and meta.json, in voxels of the same scan')
    p.add_argument('out', help='the picture to write, .tif')
    p.add_argument('--voxels', type=int, default=3, help='voxels to each side of the surface (default 3: seven depths, as in our recorded accuracy)')
    p.add_argument('--largest', action='store_true', help='the largest value over the depths instead of the mean')
    p.add_argument('--both', action='store_true', help='also one picture for each side of the surface: OUT-near.tif, towards who looks at the picture, and OUT-far.tif')
    p.add_argument('--crop', type=int, nargs=4, metavar=('ROW0', 'ROW1', 'COL0', 'COL1'), help='only these pixels of the whole picture; the ends are not included')
    p.add_argument('--scan', help='the scan that inkroute read: also write it along the same surface, OUT-scan.tif')
    p.add_argument('--factor', type=float, help="voxels of the segment's scan in one voxel of the ink volume, along an edge (default: 2 to the power of the level in run.json)")
    p.add_argument('--origin', type=float, nargs=3, default=(0, 0, 0), metavar=('Z', 'Y', 'X'), help="if the volume was cut out of a larger scan: the place of its first voxel there, in the segment's voxels")
    return p.parse_args(argv)


def main(argv=None):
    a = arguments(argv)
    ink, out = Ink(a.ink), Path(a.out)
    if a.voxels < 0 or (a.factor is not None and a.factor <= 0) or (a.factor is None and not ink.level.isdigit()):
        raise SystemExit(f'STOP: --voxels must be 0 or more, and --factor above 0; it must be given for the level "{ink.level}"')
    grid, step = segment(a.segment, a.factor or 2.**int(ink.level), a.origin)
    whole = [round(n/s) for n, s in zip(grid.shape, step)]
    r0, r1, c0, c1 = a.crop or (0, whole[0], 0, whole[1])
    if not (0 <= r0 < r1 <= whole[0] and 0 <= c0 < c1 <= whole[1]):
        raise SystemExit(f'STOP: --crop {r0} {r1} {c0} {c1} is not a part of the picture, which has {whole[0]} rows and {whole[1]} columns')
    sources = [('', ink.scan, ink.why)]
    if a.scan:
        scan = volume(a.scan, ink.level)
        if scan.shape != ink.scan.shape:
            raise SystemExit(f'STOP: the scan has the shape {scan.shape}, the ink {ink.scan.shape}; this is not the scan that was read')
        sources.append(('-scan', scan, lambda q: ((np.rint(q) < 0) | (np.rint(q) >= ink.shape)).any(1).astype(int)))
    views = {'': slice(None), **({'-near': slice(0, a.voxels+1), '-far': slice(a.voxels, None)} if a.both else {})}
    pictures = {s+v: Picture(out.with_name(out.stem+s+v+(out.suffix or '.tif')), (r1-r0, c1-c0), None if s else COLOURS, 'the scan, 0-255' if s else MEANING)
                for s, _, _ in sources for v in views}
    surface, count, zero, empty, seen = 0, np.zeros(len(WHY), int), 0, 0, []
    for top in range(r0, r1, TILE):
        rows = np.arange(top, min(top+TILE, r1))
        band = {k: np.zeros((len(rows), c1-c0), 'u1') for k in pictures}
        for left in range(c0, c1, TILE):
            r, c = (v.ravel() for v in np.meshgrid(rows, np.arange(left, min(left+TILE, c1)), indexing='ij'))
            p, n = place(grid, r*step[0], c*step[1])
            on = np.isfinite(p).all(1) & np.isfinite(n).all(1)
            if not on.any():
                continue
            r, c, p, n = r[on], c[on], p[on], n[on]
            for s, source, why in sources:
                v, w = slab(source, why, p, n, a.voxels)
                here = w[a.voxels]                                         # the surface itself decides whether a pixel counts as read
                for name, part in views.items():
                    x = across(v[part], w[part], a.largest)
                    code = np.rint(x)
                    if not s:
                        nothing = (x == 0) & (here == 0)
                        nothing[nothing] = ~ink.stored(p[nothing])
                        code = np.where(here > 0, 1, np.where(nothing, 2, np.maximum(code, 3)))
                        if not name:                                       # the numbers of the line below come from the main picture
                            surface += len(r)
                            count += np.bincount(here, minlength=len(WHY))
                            empty += int(nothing.sum())
                            zero += int(((x == 0) & (here == 0) & ~nothing).sum())
                            if (good := (x > 0) & (here == 0)).any():
                                seen.append((r[good].min(), r[good].max()+1, c[good].min(), c[good].max()+1))
                    band[s+name][r-top, c-c0] = code
        for k, rows_done in band.items():
            pictures[k].add(rows_done)
    for k in pictures.values():
        k.close()

    def share(n):
        return f'{n/max(surface, 1):.1%}'
    scored = count[0]-zero-empty
    where = '' if not seen else ' in rows {} to {}, columns {} to {}'.format(*(f([q[i] for q in seen]) for i, f in enumerate((min, max, min, max))))
    print(f'SURFACE: {share(scored)} has scores ({scored} of {surface} pixels{where}); {share(zero)} is 0 in a block with scores (no ink, set aside or not read: '
          f'the files cannot tell); {share(empty)} is in blocks without any score (most likely not read); {share(count[1:].sum())} was not read ('
          + ', '.join(f'{share(n)} {w}' for w, n in zip(WHY[1:], count[1:]))+')')
    if count[1] > surface/2:
        print('NOTE: more than half of the surface lies outside the volume. Is the segment from this scan? See also --factor and --origin.')
    if a.scan and scan.absent:
        print(f'NOTE: {len(scan.absent)} blocks of the scan are not in this copy and are black in its picture: empty there, or not copied.')
    print('WROTE', *(k.path for k in pictures.values()), f'(the whole picture has {whole[0]} rows and {whole[1]} columns)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
