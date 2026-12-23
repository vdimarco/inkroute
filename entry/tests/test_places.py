"""Tests of places.py on made-up ink volumes, and once after the package's own runner.     python tests/test_places.py

What the list must say is worked out here a second time from the whole volume at once, in the plainest way."""
import contextlib
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import places                                                              # noqa: E402
import test_package as package                                             # noqa: E402
import was_read                                                            # noqa: E402
from inkroute import volume                                                # noqa: E402

C, SHAPE = 88, (400, 530, 440)                                             # the last blocks are cut off on every axis but x
WEAK, BEST, SECOND = (40, 300, 130), (200, 100, 300), (230, 400, 60)       # corners of three planted patches, one voxel layer thick 3


def made_up(seed=0):
    """Faint scores nearly everywhere, and three patches of strong ones on flat sheets."""
    a = np.random.default_rng(seed).integers(0, 100, SHAPE).astype('u1')
    for (z, y, x), side in ((WEAK, 30), (BEST, 60), (SECOND, 45)):
        a[z:z+3, y:y+side, x:x+side] = 220
    return a


def put(folder, a, note, last=None):
    """An ink volume, or a mask, as the package writes it. last: the last finished layer of blocks."""
    out = volume.Ink(folder, a.shape, C, 8.64, note)
    for k in np.ndindex(*(-(-n//C) for n in a.shape)):
        own, full = a[tuple(slice(i*C, i*C+C) for i in k)], np.zeros((C,)*3, 'u1')
        full[tuple(slice(0, n) for n in own.shape)] = own
        out.block(k, full)
    if last is not None:
        run = dict(level='0', box=[v for n in a.shape for v in (0, n)], tower=24, inside=False)
        volume.Ink.put(Path(folder)/'run.json', json.dumps(dict(run=run)).encode())
        volume.Ink.put(Path(folder)/'progress/0-0', str(last).encode())
    return folder


def mask(folder, m):
    put(folder, m, {})
    about = json.loads((folder/'.zattrs').read_text())
    about['was_read'] = {}
    (folder/'.zattrs').write_text(json.dumps(about))
    return folder


def by_hand(a, percent=1., side=176):
    """[(z0, y0, x0, strong scores)] best first, the cut, and the strong part of all scores above 0."""
    seen = a[a > 0]
    cut = next((v for v in range(1, 256) if (seen == v).any() and (seen >= v).sum() <= percent/100*len(seen)), int(seen.max()))
    cubes = {c: a[tuple(slice(i, i+side) for i in c)] for c in ((z, y, x) for z in range(0, a.shape[0], C) for y in range(0, a.shape[1], C) for x in range(0, a.shape[2], C))}
    many = {c: int((q >= cut).sum()) for c, q in cubes.items()}
    usual, out = (seen >= cut).mean(), []
    for c, n in sorted(many.items(), key=lambda q: (-q[1], q[0])):
        if n and all(max(abs(i-j) for i, j in zip(c, d)) >= side for *d, _ in out):
            out.append((*c, n))
    return out, cut, usual


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d, self.n = Path(t.name), 0

    def list(self, ink, *more):
        self.n += 1
        out, said = self.d/f'{self.n}.csv', io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(places.main([str(ink), str(out), *map(str, more)]), 0)
        with out.open(newline='') as f:
            return [{k: float(v) if '.' in v else int(v) for k, v in r.items()} for r in csv.DictReader(f)], said.getvalue()

    def equals(self, rows, a, *more):
        want, cut, usual = by_hand(a, *more)
        self.assertEqual([(r['z0'], r['y0'], r['x0'], r['strong']) for r in rows], want[:len(rows)])
        self.assertEqual([r['place'] for r in rows], list(range(1, len(rows)+1)))
        for r in rows:
            cube = a[r['z0']:r['z1'], r['y0']:r['y1'], r['x0']:r['x1']]
            self.assertEqual((int((cube >= cut).sum()), int(cube.max())), (r['strong'], r['highest']))
            self.assertAlmostEqual(r['times_usual'], r['strong']/(cube > 0).sum()/usual, delta=.0051)
            self.assertTrue(r['z0'] <= r['z'] < r['z1'] and r['y0'] <= r['y'] < r['y1'] and r['x0'] <= r['x'] < r['x1'])
            self.assertGreaterEqual(a[r['z'], r['y'], r['x']], cut)
        return cut

    def stops(self, words, *argv):
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as e:
            places.main([*map(str, argv)])
        self.assertIn(words, str(e.exception))


class Ranking(Case):
    def test_the_list_by_hand(self):
        a = made_up()
        ink = put(self.d/'ink', a, {}, last=9)
        rows, said = self.list(ink, '--percent', .05)
        cut = self.equals(rows, a, .05)
        self.assertEqual(cut, 220)
        self.assertIn(f'a score of {cut} or more', said)
        self.assertIn('no proof of ink', said)
        for r, (z, y, x), side in zip(rows, (BEST, SECOND, WEAK), (60, 45, 30)):       # the voxel to go to lies on the planted patch
            self.assertTrue(z <= r['z'] < z+3 and y <= r['y'] < y+side and x <= r['x'] < x+side, r)
        wide, _ = self.list(ink, '--blocks', 1, '--percent', 3, '--top', 7)
        self.assertEqual(len(wide), 7)
        want, cut, _ = by_hand(a, 3., C)
        self.assertEqual([(r['z0'], r['y0'], r['x0'], r['strong']) for r in wide], want[:7])

    def test_the_voxel_lies_in_the_densest_spot(self):
        a = np.zeros((176,)*3, 'u1')
        a[5::25, 5::25, 5::25] = 200                                       # single strong scores everywhere: their middle is far from the patch
        a[150:153, 156:162, 10:16] = 200
        row, = self.list(put(self.d/'ink', a, {}, last=1))[0]
        self.assertTrue(150 <= row['z'] < 153 and 156 <= row['y'] < 162 and 10 <= row['x'] < 16, row)

    def test_nothing_special_is_told(self):
        a = np.random.default_rng(3).integers(1, 200, (352,)*3).astype('u1')
        rows, said = self.list(put(self.d/'ink', a, {}, last=3))
        self.equals(rows, a)
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(.95 < r['times_usual'] < 1.05 for r in rows), rows)
        self.assertIn('also of a scan without ink', said)

    def test_equal_scores(self):
        a = np.zeros((176,)*3, 'u1')
        a[:88] = 50
        rows, said = self.list(put(self.d/'ink', a, {}, last=1))
        self.assertEqual((len(rows), rows[0]['strong'], rows[0]['highest']), (1, 88*176*176, 50))
        self.assertIn('100.00% of the', said)


class WhatCounts(Case):
    def test_only_where_the_scan_was_read(self):
        a, m = made_up(), np.full(SHAPE, was_read.READ, 'u1')
        z, y, x = BEST
        m[z:z+3, y:y+60, x:x+60] = was_read.NOTHING_IN_THE_SCAN
        m[:, 480:] = was_read.NOT_READ
        a[:, 480:] = 0                                                     # as in a real run: no score where nothing was read
        ink, read = put(self.d/'ink', a, {}, last=9), mask(self.d/'read', m)
        rows, said = self.list(ink, '--read', read, '--percent', .05)
        self.equals(rows, np.where(m == was_read.READ, a, 0), .05)
        self.assertEqual((rows[0]['z0'], rows[0]['y0']), (88, 352))        # the second patch leads now
        self.assertNotIn('without --read', said)
        self.assertIn('without --read', self.list(ink, '--percent', .05)[1])

    def test_layers_that_are_not_finished(self):
        a = made_up()
        rows, said = self.list(put(self.d/'ink', a, {}, last=1), '--percent', .05)
        a[176:] = 0
        self.equals(rows, a, .05)
        self.assertIn('layers that are not finished', said)

    def test_after_the_runner(self):
        """Run, mask and list one after the other, as README.md says."""
        root, a = package.scan(self.d, (300, 380, 400))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(package.go(root, self.d/'ink'), 0)
            self.assertEqual(was_read.main([str(self.d/'ink'), str(self.d/'read')]), 0)
        before = package.files(self.d/'ink')
        rows, _ = self.list(self.d/'ink', '--read', self.d/'read')
        import zarr
        ink, read = (np.asarray(zarr.open_array(f'{self.d}/{n}/0', mode='r')[:]) for n in ('ink', 'read'))
        self.equals(rows, np.where(read == was_read.READ, ink, 0))
        self.assertTrue(rows and all(a[r['z'], r['y'], r['x']] > 0 for r in rows))
        self.assertTrue(package.files(self.d/'ink') == before)            # the ink is not touched

    def test_what_it_cannot_do_it_refuses(self):
        a = made_up()[:100, :100, :100]
        ink = put(self.d/'ink', a, {}, last=9)
        self.stops('no score above 0', put(self.d/'none', a*0, {}, last=9), self.d/'x.csv')
        self.stops('was not written by was_read.py', ink, self.d/'x.csv', '--read', ink)
        self.stops('It is not the mask of this run', ink, self.d/'x.csv', '--read', mask(self.d/'short', np.full((100, 100, 99), 2, 'u1')))
        self.stops('where the ink has scores', ink, self.d/'x.csv', '--read', mask(self.d/'unread', np.zeros(a.shape, 'u1')))
        early = np.full(a.shape, was_read.READ, 'u1')                      # as if the mask had been made before the last layers were read
        early[50:] = was_read.NOT_READ
        self.stops('Make a new one with was_read.py', ink, self.d/'x.csv', '--read', mask(self.d/'early', early))
        self.stops('--percent between', ink, self.d/'x.csv', '--percent', 100)
        self.assertFalse((self.d/'x.csv').exists())
        (self.d/'y.csv').write_text('kept')
        self.stops('exists', ink, self.d/'y.csv')
        self.assertEqual((self.d/'y.csv').read_text(), 'kept')


if __name__ == '__main__':
    unittest.main()
