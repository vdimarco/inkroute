"""Where to look first: a ranked list of the places with the most strong scores in an ink volume

    python places.py INK.zarr PLACES.csv --read READ.zarr          (python places.py --help)

READ.zarr comes from was_read.py and is optional. With it, scores that lie where the scan itself holds nothing are left out.

A score is "strong" if it is among the highest of this run: by default the highest 1% of all scores above 0. A place is a cube of 2 blocks of the
volume, 176 voxels a side. Places are ranked by their number of strong scores and do not overlap. One row for each, best first:

  place                   1 is the first
  z, y, x                 a voxel to go to: a strong score in the densest spot of the place
  z0, z1, y0, y1, x0, x1  the cube; the upper ends are not included. Voxels of the level that was read
  strong                  how many strong scores it holds
  times_usual             the part of its scores above 0 that is strong, over the same part of the whole run. High values come without ink too
  highest                 its highest score, 0 to 255

THIS IS NO PROOF OF INK. A list always comes out, also from a scan without any ink, because "strong" only means strong for this run. For the same
reason the lists of two scans cannot be compared. It needs no card. Nothing in INK.zarr is changed."""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np

import look
import was_read

SPOT = 22                                                                  # voxels a side of the small cubes in which the densest spot is looked for


def scores(ink, mask, k):
    """Block k of the ink, with 0 where the mask does not say "read"."""
    a = ink.scan.block(k)
    if mask is None:
        return a
    m = mask.block(k)
    if (a[m == was_read.NOT_READ] > 0).any():
        raise SystemExit(f'STOP: the mask says "not read" in block {k}, where the ink has scores. It is not finished, was made before the run was, or belongs '
                         'to another run. Make a new one with was_read.py')
    return np.where(m == was_read.READ, a, 0)


def mask_of(path, ink):
    mask, about = look.volume(path, '0'), Path(path)/'.zattrs'
    if not about.is_file() or 'was_read' not in json.loads(about.read_text()):
        raise SystemExit(f'STOP: {path} was not written by was_read.py')
    if tuple(mask.shape) != tuple(ink.scan.shape) or tuple(mask.chunks) != tuple(ink.scan.chunks):
        raise SystemExit(f'STOP: {path} has the shape {tuple(mask.shape)} and the ink {tuple(ink.scan.shape)}. It is not the mask of this run')
    return mask


def windows(grid, n):
    """Sums over n x n x n blocks, at the first block of each such cube."""
    for axis in range(3):
        c = np.cumsum(np.pad(grid, [(1, n-1) if i == axis else (0, 0) for i in range(3)]), axis)
        grid = np.take(c, np.arange(n, c.shape[axis]), axis)-np.take(c, np.arange(c.shape[axis]-n), axis)
    return grid


def go_to(cube, cut):
    """The strong voxel nearest to the middle of the strong voxels in the densest small cube."""
    at = np.argwhere(cube >= cut)
    spots, which, many = np.unique(at//SPOT, axis=0, return_inverse=True, return_counts=True)
    own = at[which.ravel() == many.argmax()]
    return own[((own-own.mean(0))**2).sum(1).argmin()]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ink', help='folder written by inkroute')
    p.add_argument('out', type=Path, help='table to write (.csv); it must not exist')
    p.add_argument('--read', help='the volume that was_read.py wrote for this ink')
    p.add_argument('--top', type=int, default=50, help='how many places at most (default 50)')
    p.add_argument('--percent', type=float, default=1., help='the highest PERCENT of all scores above 0 count as strong (default 1)')
    p.add_argument('--blocks', type=int, default=2, help='side of a place in blocks of 88 voxels (default 2)')
    a = p.parse_args(argv)
    if a.top < 1 or a.blocks < 1 or not 0 < a.percent < 100:
        raise SystemExit('STOP: --top and --blocks must be 1 or more, --percent between 0 and 100')
    if a.out.exists():
        raise SystemExit(f'STOP: {a.out} exists')
    ink = look.Ink(a.ink)
    mask, C, grid = mask_of(a.read, ink) if a.read else None, ink.chunk, tuple(int(n) for n in -(-ink.shape//ink.chunk))

    held, counts, late = [], [], 0
    first = ink.lo//C
    for d in np.ndindex(*(-(-ink.hi//C)-first)):
        k = tuple(int(i) for i in first+d)
        if not ink.scan.there(k):                                          # a block that holds only 0 is not stored
            continue
        if k[0] > ink.last[k[1], k[2]]:
            late += 1
            continue
        n = np.bincount(scores(ink, mask, k).ravel(), minlength=256)
        n[0] = 0
        if n.any():
            held.append(k)
            counts.append(n.astype('u4'))
    if not held:
        raise SystemExit(f'STOP: {a.ink} holds no score above 0{" where the scan was read" if a.read else ""}, so there is nothing to rank')
    counts, total = np.array(counts), np.sum(counts, 0, dtype='i8')
    above = total[::-1].cumsum()[::-1]                                     # above[v]: how many scores are v or higher
    there = np.flatnonzero(total)
    cut = int(next((v for v in there if above[v] <= a.percent/100*above[1]), there[-1]))      # equal scores can make the highest one more than PERCENT: then it alone counts

    strong, some = np.zeros(grid, 'i8'), np.zeros(grid, 'i8')
    at = tuple(np.array(held).T)
    strong[at], some[at] = counts[:, cut:].sum(1), counts.sum(1)
    strong, some = windows(strong, a.blocks), windows(some, a.blocks)
    usual, rows = above[cut]/above[1], []
    while len(rows) < a.top and strong.max() > 0:
        k = np.array(np.unravel_index(strong.argmax(), grid))              # of equal ones the first in z, y, x
        cube = np.zeros((a.blocks*C,)*3, 'u1')
        for d in np.ndindex(*(a.blocks,)*3):
            b = tuple(int(v) for v in k+d)
            if all(i < n for i, n in zip(b, grid)) and ink.scan.there(b) and b[0] <= ink.last[b[1], b[2]]:
                own = scores(ink, mask, b)
                cube[tuple(slice(i*C, i*C+n) for i, n in zip(d, own.shape))] = own
        lo, hi = k*C, np.minimum((k+a.blocks)*C, ink.shape)
        rows.append([len(rows)+1, *map(int, lo+go_to(cube, cut)), *(int(v) for pair in zip(lo, hi) for v in pair), int(strong[tuple(k)]),
                     f'{strong[tuple(k)]/some[tuple(k)]/usual:.2f}', int(cube.max())])
        strong[tuple(slice(max(i-a.blocks+1, 0), i+a.blocks) for i in k)] = 0       # nothing that overlaps it is taken again

    text = io.StringIO()
    csv.writer(text, lineterminator='\n').writerows([['place', 'z', 'y', 'x', 'z0', 'z1', 'y0', 'y1', 'x0', 'x1', 'strong', 'times_usual', 'highest'], *rows])
    a.out.write_text(text.getvalue())
    print(f'WROTE {a.out}: {len(rows)} places. Strong here means a score of {cut} or more: {above[cut]/above[1]:.2%} of the {above[1]:,} scores above 0.')
    print(f'"times_usual" is {rows[0][11]} for the first place and {rows[-1][11]} for the last one listed. High values come without ink too: a run of the made-up volume gave 2.96 with --read and 3.58 without it.')
    print('This is no proof of ink: a list comes out of any run, also of a scan without ink. Look at each place in the scan.')
    if late:
        print(f'NOTE: {late} blocks belong to layers that are not finished. They are not counted.')
    if mask is None:
        print('NOTE: without --read, scores beside missing or empty parts of the scan count too, and can lead the list.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
