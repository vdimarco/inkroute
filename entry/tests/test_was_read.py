"""Tests of was_read.py on made-up scans, read by the package's own runner with a stand-in for the network.     python tests/test_was_read.py

What the mask must say is worked out here a second time in the plainest way: every crop that holds enough of the scan adds its weights to one array."""
import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

import numpy as np
import zarr

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import test_package as package                                             # noqa: E402
import was_read                                                            # noqa: E402
from inkroute import blend                                                 # noqa: E402

SHAPE = (420, 380, 400)


def expected(a, box=None, inside=False):
    """(mask, number of crops read) for the scan a."""
    box, edge = box or [v for n in a.shape for v in (0, n)], 264
    mass, w, read = np.zeros(a.shape, 'i8'), blend.whole(edge), 0
    for c in blend.corners(package.SETTINGS['grids'], a.shape, edge, box, inside):
        at = tuple(slice(i, i+edge) for i in c)
        own = a[at]
        if np.count_nonzero(own)/edge**3 >= .05:
            mass[at] += w[tuple(slice(0, n) for n in own.shape)]
            read += 1
    keep = np.zeros(a.shape, bool)
    keep[tuple(slice(*box[2*i:2*i+2]) for i in range(3))] = True
    return np.where(keep & (mass >= blend.LEAST), np.where(a > 0, 2, 1), 0), read


def values(folder):
    return np.asarray(zarr.open_array(f'{folder}/0', mode='r')[:])


class Mask(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = tempfile.TemporaryDirectory()
        cls.addClassCleanup(t.cleanup)
        cls.d = Path(t.name)
        cls.hole = (1, 1, 1)                                               # a block of the scan that is not in the copy
        cls.root, cls.a = package.scan(cls.d, SHAPE, cls.hole)
        cls.a[128:256, 128:256, 128:256] = 0
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert package.go(cls.root, cls.d/'ink') == 0
        cls.n = 0

    def mask(self, ink, *more):
        type(self).n += 1
        out, said = self.d/f'mask{self.n}', io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(was_read.main([str(ink), str(out), *map(str, more)]), 0)
        return values(out), said.getvalue(), out

    def run_quietly(self, out, *more, run=package.stand_in):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(package.go(self.root, out, *more, run=run), 0)
        return out

    def test_a_whole_run(self):
        before = package.files(self.d/'ink')
        got, said, out = self.mask(self.d/'ink')
        want, read = expected(self.a)
        np.testing.assert_array_equal(got, want)
        self.assertEqual(set(np.unique(want)), {0, 1, 2})
        self.assertEqual(want[190, 190, 190], 1)                           # the missing block: read, but there is nothing in the scan
        self.assertIn(f'CHECKED: the run read {read} crops', said)
        ink = values(self.d/'ink')
        self.assertFalse((ink[want == 0] > 0).any())
        shares = re.search(r'Of the ([\d,]+) voxels asked for: ([\d.]+%) not read, ([\d.]+%) read where the scan holds 0, ([\d.]+%) read; of these last, ([\d.]+%)', said).groups()
        self.assertEqual(shares, (f'{want.size:,}', *(f'{(want == v).mean():.1%}' for v in range(3)), f'{(ink[want == 2] == 0).mean():.1%}'))
        self.assertTrue(package.files(self.d/'ink') == before)            # the ink is not touched
        about, of = json.loads((out/'.zattrs').read_text()), json.loads((self.d/'ink/.zattrs').read_text())
        self.assertEqual(about['multiscales'][0]['datasets'], of['multiscales'][0]['datasets'])      # lies on the ink, with the same voxel size
        self.assertEqual(about['was_read']['values'], was_read.MEANING)

    def test_a_range_and_inside(self):
        for name, box, inside in (('range', [100, 333, 30, 380, 0, 301], False), ('inside', [50, 400, 0, 380, 0, 400], True)):
            with self.subTest(name):
                more = [v for n, q in zip(('--z0', '--z1', '--y0', '--y1', '--x0', '--x1'), box) for v in (n, q)]
                got, said, _ = self.mask(self.run_quietly(self.d/name, *more, *['--inside']*inside))
                want, read = expected(self.a, box, inside)
                np.testing.assert_array_equal(got, want)
                self.assertTrue((want == 2).any())
                self.assertIn(f'CHECKED: the run read {read} crops', said)

    def test_the_same_command_once_more_after_the_end(self):
        """A second run that reads nothing leaves the check in place; after a third, or a second that read something, the count is not compared."""
        again = self.run_quietly(self.run_quietly(self.d/'again'))
        want, read = expected(self.a)
        got, said, _ = self.mask(again)
        np.testing.assert_array_equal(got, want)
        self.assertIn(f'CHECKED: the run read {read} crops', said)
        self.assertNotIn('NOT CHECKED', said)
        lines = (again/'finished.jsonl').read_text().splitlines()
        self.assertEqual([json.loads(q)['read'] for q in lines], [read, 0])
        for other in ([*lines, lines[1]], [lines[0], json.dumps({**json.loads(lines[1]), 'read': 1})], lines[1:]):
            (again/'finished.jsonl').write_text('\n'.join(other)+'\n')
            got, said, _ = self.mask(again)
            np.testing.assert_array_equal(got, want)
            self.assertIn('NOT CHECKED', said)

    def test_a_run_that_was_not_finished(self):
        shutil.copytree(self.d/'ink', self.d/'half')
        mark, = (self.d/'half/progress').iterdir()
        mark.write_text('1')                                               # only the layers z 0 to 175 are finished
        (self.d/'half/finished.jsonl').unlink()
        got, said, _ = self.mask(self.d/'half')
        want, _ = expected(self.a)
        want[176:] = 0
        np.testing.assert_array_equal(got, want)
        self.assertIn('NOT CHECKED', said)

    def test_a_mask_that_was_cut_off_has_no_mark(self):
        """The mark that says "written by was_read.py" comes last, so nothing takes half a mask for a whole one."""
        real, seen = was_read.volume.Ink.block, []

        def stops(own, k, m):
            if len(seen) == 3:
                raise KeyboardInterrupt
            seen.append(k)
            return real(own, k, m)

        was_read.volume.Ink.block = stops
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(KeyboardInterrupt):
                was_read.main([str(self.d/'ink'), str(self.d/'cut')])
        finally:
            was_read.volume.Ink.block = real
        self.assertNotIn('was_read', json.loads((self.d/'cut/.zattrs').read_text()))

    def test_a_crop_without_an_answer_is_told(self):
        calls = []

        def silent_once(cube, *more):
            v = package.stand_in(cube, *more)
            calls.append(v is not None)
            return None if sum(calls) == 3 and calls[-1] else v
        _, said, _ = self.mask(self.run_quietly(self.d/'silent', run=silent_once))
        read = expected(self.a)[1]
        self.assertIn(f'NOTE: this mask counts {read} crops as read and the run {read-1}.', said)

    def stops(self, words, *argv):
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as e:
            was_read.main([*map(str, argv)])
        self.assertTrue(str(e.exception).startswith('STOP: '), e.exception)
        self.assertIn(words, str(e.exception))

    def test_another_scan_is_noticed(self):
        package.put(self.d/'empty', np.zeros(SHAPE, 'u1'))
        self.stops('It is not the scan of that run', self.d/'ink', self.d/'m-empty', '--scan', self.d/'empty')
        package.put(self.d/'short', self.a[:-1])
        self.stops('this scan has the shape', self.d/'ink', self.d/'m-short', '--scan', self.d/'short')
        self.assertFalse((self.d/'m-short').exists())

    def test_scores_where_nothing_can_have_been_read(self):
        """The same with a run whose number of crops is not known: then only the scores themselves show it."""
        shutil.copytree(self.d/'ink', self.d/'no-count')
        (self.d/'no-count/finished.jsonl').unlink()
        package.put(self.d/'nothing', np.zeros(SHAPE, 'u1'))
        self.stops('has scores where this scan gives nothing to read', self.d/'no-count', self.d/'m-nothing', '--scan', self.d/'nothing')

    def test_what_it_cannot_do_it_refuses(self):
        (self.d/'there').mkdir()
        self.stops('exists', self.d/'ink', self.d/'there')
        shutil.copytree(self.d/'ink', self.d/'bare')
        shutil.rmtree(self.d/'bare/progress')
        self.stops('nobody can say what was read', self.d/'bare', self.d/'m-bare')


if __name__ == '__main__':
    unittest.main()
