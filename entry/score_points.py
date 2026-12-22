"""The accuracy table of our front page, from your own run:     python score_points.py POINTS.npz INK.zarr [INK.zarr ...]

POINTS.npz is the points file of the public benchmark in vesuvius-ink3d (github.com/yuichi916/vesuvius-ink3d, MIT, commit 770107e). Their command
`python benchmark.py points benchmark` makes it from the public meshes and ink labels of PHerc0841. It is not in this package.
INK.zarr is a volume written by inkroute. Give one for each of the benchmark's six boxes, in any order, or fewer.

A point that the run did not read is left out, and the table says so. A block that is not stored counts as 0, "no ink": inkroute stores no block
that holds only 0, and nothing in its files tells an empty block from a lost one. The number of such points is printed."""
import argparse
from pathlib import Path

import numpy as np

import look

HALF = 4                                                                   # voxels to each side of the sheet
SHEETS = {'0': 'w00', '1': 'ag896', '2': 'ag405'}                          # the first figure of a tile's name in the points file
POINTS, SHAPE = 60213, (19400, 7703, 7703)                                 # the benchmark's points, and the scan they belong to
VIEWS = {'mean 3': lambda v: v[HALF-3:HALF+4].mean(0), 'mean 4': lambda v: v.mean(0), 'greatest 4': lambda v: v.max(0)}
MEANING = """
What the rows mean
  AUC          Take one point with ink and one without, at random: the chance that the one with ink has the higher score.
               1 is perfect, .5 is chance.
  Tile         A small square of a sheet; the benchmark has six. Its AUC is worked out like that of a sheet, from the points that were read.
  Sheet        All points of one sheet. The score of a point is the mean of 7 readings on a straight line through the sheet,
               from 3 voxels on one side to 3 voxels on the other.
  Mean         The plain average of the sheets above it. Each sheet counts the same, however many points it has.
  4 voxels     The same average with 9 readings, 4 voxels to each side: once with their mean, once with the greatest of them.
We used these labels while we built inkroute. This is no independent test, and it says nothing about other scrolls."""


def auc(score, ink):
    """The chance that a point with ink scores above one without. Equal scores count half."""
    _, place, many = np.unique(score, return_inverse=True, return_counts=True)
    rank, n = (np.cumsum(many)-(many-1)/2)[place], int(ink.sum())
    return float((rank[ink].sum()/n-(n+1)/2)/(len(ink)-n))


def tiles(path):
    """The points, their normals (both turned to z, y, x) and "has ink" for each tile of the points file."""
    with np.load(path, allow_pickle=False) as z:
        keys = sorted(k[1:] for k in z.files if k[0] == 'p')
        if not keys or sorted(z.files) != sorted(a+k for a in 'pny' for k in keys):
            raise SystemExit(f'STOP: {path} is not the points file of the benchmark: it holds {z.files}')
        out = {k: (z['p'+k][:, ::-1], z['n'+k][:, ::-1], z['y'+k].astype(bool)) for k in keys}
    for k, (p, n, ink) in out.items():
        if not (p.shape == n.shape == (len(ink), 3) and np.isfinite(p).all() and np.allclose(np.linalg.norm(n, axis=1), 1, atol=1e-3)):
            raise SystemExit(f'STOP: tile {k} of {path} must have finite points and normals of length 1')
    return out


def pick(inks, p, n):
    """The volume that read the most points of a tile, and which ones: all 9 places on the line through the sheet must have been read."""
    q = (p+np.arange(-HALF, HALF+1)[:, None, None]*n).reshape(-1, 3)
    read = [(ink.why(q).reshape(-1, len(p)) == 0).all(0) for ink in inks]
    count = [int(r.sum()) for r in read]
    if max(count) and count.count(max(count)) > 1:
        raise SystemExit('STOP: these volumes hold the same tile; give only one of them: '+', '.join(i.scan.path for i, c in zip(inks, count) if c == max(count)))
    best = int(np.argmax(count))
    return best, read[best]


def figure(x):
    return f'{x:.4f}'.removeprefix('0')


def main(argv=None):
    a = argparse.ArgumentParser(description='The accuracy table of our front page, from the points file of a public benchmark and volumes written by inkroute.')
    a.add_argument('points', type=Path, help='points.npz, made by benchmark.py of vesuvius-ink3d')
    a.add_argument('ink', nargs='+', help='folders written by inkroute, one for each box of the benchmark')
    a = a.parse_args(argv)
    parts, inks = tiles(a.points), [look.Ink(i) for i in a.ink]
    total = sum(len(t[2]) for t in parts.values())
    if total != POINTS:
        print(f'NOTE: this file has {total:,} points and the one behind our table {POINTS:,}. The figures cannot be compared with ours.')
    for i in inks:
        if i.level != '0' or (total == POINTS and tuple(i.shape) != SHAPE):
            raise SystemExit(f'STOP: {i.scan.path} has the shape {tuple(map(int, i.shape))} at level {i.level}. The points belong to level 0 of the scan with the shape {SHAPE}.')

    sheets, used = {}, set()
    for k, (p, n, ink) in parts.items():
        best, read = pick(inks, p, n)
        s = sheets.setdefault(SHEETS.get(k.split('_')[0], k.split('_')[0]), dict(all=0, ink=[], values=[]))
        s['all'] += len(ink)
        if not read.any():
            print(f'Tile {k}: none of its {len(ink):,} points was read')
            continue
        used.add(best)
        v, _ = look.slab(inks[best].scan, inks[best].why, p[read], n[read], HALF)
        s['ink'].append(ink[read])
        s['values'].append(v)
        print(f'Tile {k}: {read.sum():,} of {len(ink):,} points read, {(~inks[best].stored(p[read])).sum():,} of them in blocks that are not stored '
              f'(counted as 0), AUC {figure(auc(VIEWS["mean 3"](v), ink[read])) if 0 < ink[read].sum() < read.sum() else "none"}, from {Path(inks[best].scan.path).name}')
    for i in set(range(len(inks)))-used:
        print(f'NOTE: {inks[i].scan.path} was not used: no tile, or fewer points of it than another volume.')

    rows, whole = [], True
    for name, s in sheets.items():
        ink = np.concatenate(s['ink']) if s['ink'] else np.zeros(0, bool)
        s['auc'] = {w: auc(f(np.concatenate(s['values'], 1)), ink) for w, f in VIEWS.items()} if 0 < ink.sum() < len(ink) else None
        full = len(ink) == s['all'] and s['auc'] is not None
        whole &= full
        rows.append((f'Sheet {name}'+('' if full else ', NOT WHOLE'), f'{len(ink):,}'+('' if len(ink) == s['all'] else f' of {s["all"]:,}'), figure(s['auc']['mean 3']) if s['auc'] else 'none'))
    many = {1: 'one sheet', 2: 'two sheets', 3: 'three sheets'}.get(len(sheets), f'{len(sheets)} sheets')
    for name, w in ((f'Mean of the {many}', 'mean 3'), ('Same, mean over 4 voxels to each side', 'mean 4'), ('Same, greatest within 4 voxels', 'greatest 4')):
        rows.append((name, f'{total:,}' if whole else '', figure(np.mean([s['auc'][w] for s in sheets.values()])) if whole else 'none'))
    print(f'\n{"":<40}{"Points":>18}{"AUC":>8}')
    for r in rows:
        print(f'{r[0]:<40}{r[1]:>18}{r[2]:>8}')
    if not whole:
        print('\nNOT WHOLE: some points were not read, or a sheet has points of one kind only. A figure for part of a sheet cannot be compared with our\n'
              'front page, and no mean is given.')
    print(MEANING)
    return 0 if whole else 1


if __name__ == '__main__':
    raise SystemExit(main())
