"""Tests of read_box.py against a made-up server on this computer, with a stand-in for the network.     python tests/test_read_box.py

The whole way: a made-up scan is copied from the server, read, and marked. The result must be the one of the package run by hand on the same scan."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import get_box                                                             # noqa: E402
import read_box                                                            # noqa: E402
import test_get_box as server                                              # noqa: E402
import test_package as package                                             # noqa: E402
import test_was_read as marks                                              # noqa: E402
import was_read                                                            # noqa: E402
from inkroute import network, route                                        # noqa: E402

SHAPE, BOX = (360, 352, 352), [0, 352, 0, 352, 0, 352]
NAME = server.PATH.rsplit('/', 1)[1].removesuffix('.zarr')


class WholeWay(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)
        self.scan, self.a = package.scan(self.d, SHAPE)
        self.s = server.Server()
        self.addCleanup(self.s.server_close)
        self.addCleanup(self.s.shutdown)
        self.s.files = {str(f.relative_to(self.scan)): f.read_bytes() for f in self.scan.rglob('*') if f.is_file()}
        (self.d/'weights').write_bytes(b'made up')
        for p in (mock.patch.object(get_box, 'BUCKET', self.s.url), mock.patch.object(get_box, 'WAIT', .001), mock.patch.object(network, 'load', return_value={}),
                  mock.patch.object(route, 'run', package.stand_in)):
            p.start()
            self.addCleanup(p.stop)

    def go(self, *more, box=BOX, weights='weights'):
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(io.StringIO()):
            code = read_box.main([server.ADDRESS, str(self.d/'new'), '--box', *map(str, box), '--weights', str(self.d/weights), '--device', 'cpu', *more])
        return code, said.getvalue()

    def by_hand(self, *more):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(package.go(self.scan, self.d/'hand', *more), 0)
        return package.files(self.d/'hand')

    def test_copy_read_and_mark(self):
        code, said = self.go('--go')
        self.assertEqual(code, 0)
        ink, read = self.d/f'new/{NAME}-0-0-0-ink.zarr', self.d/f'new/{NAME}-0-0-0-read.zarr'
        self.assertTrue(package.files(ink) == self.by_hand('--inside', '--z1', 352), 'the scores differ from the run by hand')      # assertEqual would compare millions of bytes in words
        want, n = marks.expected(self.a, BOX, inside=True)
        np.testing.assert_array_equal(marks.values(read), want)
        self.assertIn(f'CHECKED: the run read {n} crops', said)
        self.assertLess(said.index('TO DOWNLOAD'), said.index('Reading the box now'))
        self.s.seen.clear()
        code, said = self.go('--go')                                       # once more: nothing is fetched, read or written again
        self.assertEqual((code, self.s.got('GET')), (0, []))
        self.assertIn('"crops": 0', said)
        self.assertIn('is there already', said)

    def test_around(self):
        box = [100, 200, 100, 180, 90, 200]
        code, _ = self.go('--go', '--around', box=box)
        self.assertEqual(code, 0)
        self.assertTrue(package.files(self.d/f'new/{NAME}-100-100-90-ink.zarr') ==
                        self.by_hand(*(v for n, q in zip(('--z0', '--z1', '--y0', '--y1', '--x0', '--x1'), box) for v in (n, q))), 'the scores differ from the run by hand')

    def test_only_the_size_without_go(self):
        code, said = self.go(weights='not there yet')
        self.assertEqual((code, self.s.got('GET')), (0, []))
        self.assertIn('TO DOWNLOAD: 56.6 MB in 27 blocks', said)
        self.assertFalse((self.d/'new').exists())

    def test_nothing_is_downloaded_for_a_run_that_cannot_work(self):
        for words, more, how in (('are not there', ['--go'], dict(weights='nowhere')), ('at least 351 voxels', ['--go'], dict(box=[0, 350, 0, 352, 0, 352]))):
            with self.assertRaisesRegex(SystemExit, words):
                self.go(*more, **how)
        self.assertEqual(self.s.seen, [])

    def test_without_a_card_nothing_is_downloaded(self):
        words = 'no usable graphics card was found, and nothing was downloaded.*nvidia-smi shows CUDA 13.0 or higher.*virtual environment.*Without a card, run again with --device cpu.*not tried on a real box'
        with mock.patch.dict(sys.modules, torch=None), self.assertRaisesRegex(SystemExit, words):      # torch is missing or broken
            self.go('--go', '--device', 'cuda')
        with mock.patch('torch.cuda.is_available', return_value=False):    # no card, or a driver too old for torch
            with self.assertRaisesRegex(SystemExit, words):
                self.go('--go', '--device', 'cuda')
            self.assertEqual(self.s.seen, [])
            self.assertFalse((self.d/'new').exists())
            code, said = self.go('--device', 'cuda')                       # the size alone needs no card
            self.assertEqual(code, 0)
            self.assertIn('TO DOWNLOAD: 56.6 MB in 27 blocks', said)

    def test_a_copy_that_stops_is_not_read(self):
        self.s.fault = {('GET', '0/1/1/1'): (503, 99)}
        with self.assertRaisesRegex(SystemExit, 'Nothing was taken as empty'):
            self.go('--go')
        self.assertEqual(list((self.d/'new').glob('*-ink.zarr')), [])
        self.s.fault = {}
        self.assertEqual(self.go('--go')[0], 0)

    def test_a_run_that_fails_gets_no_mask(self):
        def fails(*a, **k):
            raise RuntimeError('made up')
        with mock.patch.object(route, 'run', fails):
            self.assertEqual(self.go('--go')[0], 4)
        self.assertEqual(list((self.d/'new').glob('*-read.zarr')), [])

    def test_a_mask_that_was_cut_off_is_not_taken(self):
        real, seen = was_read.volume.Ink.block, []

        def stops(own, k, m):
            if own.root.name.endswith('-read.zarr') and seen.append(k) is None and len(seen) == 3:
                raise KeyboardInterrupt
            return real(own, k, m)
        with mock.patch.object(was_read.volume.Ink, 'block', stops), self.assertRaises(KeyboardInterrupt):
            self.go('--go')
        with self.assertRaisesRegex(SystemExit, 'was not finished'):
            self.go('--go')


if __name__ == '__main__':
    unittest.main()
