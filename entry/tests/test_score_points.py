"""Tests of score_points.py on made-up points and volumes.     python tests/test_score_points.py

All points lie on whole voxels and all normals along an axis. So every reading is one voxel, and the right figures are worked out here by looking the
voxels up and comparing every point with ink with every point without."""
import contextlib
import io
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import score_points                                                        # noqa: E402
from test_look import ink_volume                                           # noqa: E402

SIZE, KEYS = (180, 190, 200), ('0_0', '0_1', '1_0', '2_0')
NAMES = {'0': 'Sheet w00', '1': 'Sheet ag896', '2': 'Sheet ag405'}


def noise(seed=0):
    return np.random.default_rng(seed).integers(1, 256, SIZE).astype('u1')


def points(a, keys=KEYS, n=200, lo=(10, 10, 10), hi=(170, 180, 190), seed=1):
    """Points and normals in x, y, z, as in the benchmark's file."""
    r, out = np.random.default_rng(seed), {}
    for k in keys:
        p, d = r.integers(lo, hi, (n, 3)), np.eye(3)[r.integers(0, 3, n)]*r.choice([-1, 1], (n, 1))
        out.update({'p'+k: p[:, ::-1].astype(float), 'n'+k: d[:, ::-1], 'y'+k: a[tuple(p.T)]+r.normal(0, 60, n) > 150})
    return out


def pairs(v, ink):
    return np.mean((v[ink][:, None] > v[~ink])+.5*(v[ink][:, None] == v[~ink]))


def by_hand(a, z, keys=KEYS, view=lambda v: v[1:8].mean(0)):
    """The AUC of each sheet."""
    out = {}
    for s in sorted({k[0] for k in keys}):
        of = [k for k in keys if k[0] == s]
        v = [view(np.array([a[tuple((z['p'+k]+t*z['n'+k])[:, ::-1].astype(int).T)] for t in range(-4, 5)]).astype(float)) for k in of]
        out[NAMES[s]] = pairs(np.concatenate(v), np.concatenate([z['y'+k] for k in of]))
    return out


def four(x):
    return f'{x:.4f}'.removeprefix('0')


class Table(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.at, self.a = Path(t.name), noise()

    def score(self, z, *inks):
        np.savez(self.at/'points.npz', **z)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = score_points.main([str(self.at/'points.npz'), *map(str, inks)])
        rows = re.findall(r'^((?:Sheet|Mean of|Same,).*?) {2,}(?:(\d[\d,]*(?: of [\d,]+)?) +)?(\.\d{4}|1\.0000|none)$', said.getvalue(), re.M)
        return code, {name: (n, x) for name, n, x in rows}, said.getvalue()

    def test_equal_scores_count_half(self):
        r = np.random.default_rng(2)
        v, ink = r.integers(0, 6, 80).astype(float), r.random(80) < .3
        self.assertAlmostEqual(score_points.auc(v, ink), pairs(v, ink), 12)

    def test_the_table_by_hand(self):
        z = points(self.a)
        code, table, said = self.score(z, ink_volume(self.at/'i', self.a))
        three, wide, top = (by_hand(self.a, z, view=f) for f in (lambda v: v[1:8].mean(0), lambda v: v.mean(0), lambda v: v.max(0)))
        self.assertEqual((code, table), (0, {
            'Sheet w00': ('400', four(three['Sheet w00'])), 'Sheet ag896': ('200', four(three['Sheet ag896'])), 'Sheet ag405': ('200', four(three['Sheet ag405'])),
            'Mean of the three sheets': ('800', four(np.mean([*three.values()]))),
            'Same, mean over 4 voxels to each side': ('800', four(np.mean([*wide.values()]))),
            'Same, greatest within 4 voxels': ('800', four(np.mean([*top.values()])))}))
        self.assertGreater(len({x for _, x in table.values()}), 4)         # the rows do differ
        self.assertIn('cannot be compared with ours', said)                # 800 points and not 60,213

    def test_points_that_were_not_read_are_left_out_and_told(self):
        z = points(self.a, lo=(20, 20, 20), hi=(150, 160, 170))
        z['p1_0'][:40] += [0, 0, 1000]
        z['p2_0'][:7, 2], z['n2_0'][:7] = 156, (0, 0, 1)                   # the ninth reading is at z = 160, just outside the range of the run
        code, table, said = self.score(z, ink_volume(self.at/'i', self.a, box=[10, 160, 0, 190, 0, 200]))
        kept = {**z, **{c+'1_0': z[c+'1_0'][40:] for c in 'pny'}, **{c+'2_0': z[c+'2_0'][7:] for c in 'pny'}}
        want = by_hand(self.a, kept)
        self.assertEqual(code, 1)
        self.assertEqual(table['Sheet ag896, NOT WHOLE'], ('160 of 200', four(want['Sheet ag896'])))
        self.assertEqual(table['Sheet ag405, NOT WHOLE'], ('193 of 200', four(want['Sheet ag405'])))
        self.assertEqual(table['Mean of the three sheets'], ('', 'none'))
        self.assertIn('no mean is given', said)

    def test_a_block_that_is_not_stored_counts_as_0_and_is_told(self):
        z, gone = points(self.a), self.a.copy()
        gone[88:176, :88, 88:176] = 0
        code, table, said = self.score(z, ink_volume(self.at/'i', self.a, stored=lambda k: k != (1, 0, 1)))
        for k in KEYS:
            n = int((z['p'+k][:, ::-1].astype(int)//88 == (1, 0, 1)).all(1).sum())
            self.assertGreater(n, 5)
            self.assertIn(f'Tile {k}: 200 of 200 points read, {n} of them in blocks that are not stored', said)
        self.assertEqual((code, table['Sheet w00'][1]), (0, four(by_hand(gone, z)['Sheet w00'])))
        self.assertNotEqual(table['Sheet w00'][1], four(by_hand(self.a, z)['Sheet w00']))

    def test_each_tile_finds_its_volume_and_none_counts_twice(self):
        b = noise(5)
        z = {**points(self.a, ('0_0', '1_0'), hi=(80, 180, 190)), **points(b, ('0_1', '2_0'), lo=(100, 10, 10), seed=3)}
        one, two = ink_volume(self.at/'one', self.a, box=[0, 90, 0, 190, 0, 200]), ink_volume(self.at/'two', b, box=[90, 180, 0, 190, 0, 200])
        want = {k: four(v) for k, v in by_hand(np.concatenate([self.a[:90], b[90:]]), z).items()}
        for order in ((one, two), (two, one)):
            code, table, _ = self.score(z, *order)
            self.assertEqual((code, {k: table[k][1] for k in want}), (0, want))
        with self.assertRaisesRegex(SystemExit, 'the same tile; give only one of them'):
            self.score(z, one, two, ink_volume(self.at/'again', self.a, box=[0, 90, 0, 190, 0, 200]))

    def test_other_files_are_refused(self):
        z, ink = points(self.a), ink_volume(self.at/'i', self.a)
        for change, words in ((dict(p0_0=np.full((200, 3), np.nan)), 'finite points'), (dict(n0_0=z['n0_0']*2), 'length 1'), (dict(extra=np.zeros(3)), 'not the points file')):
            with self.assertRaisesRegex(SystemExit, words):
                self.score({**z, **change}, ink)
        with self.assertRaisesRegex(SystemExit, 'at level 1'):
            self.score(z, ink_volume(self.at/'coarse', self.a, level='1'))
        with mock.patch.object(score_points, 'POINTS', 800), self.assertRaisesRegex(SystemExit, 'the scan with the shape'):
            self.score(z, ink)


if __name__ == '__main__':
    unittest.main()
