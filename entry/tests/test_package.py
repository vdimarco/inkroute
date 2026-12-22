"""Invented volumes and a stand-in for the network; needs no card, no weights and no scan.     python -m unittest discover -s tests"""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
import torch
import zarr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inkroute.__main__ as main                                           # noqa: E402
from inkroute import blend, network, route, volume                         # noqa: E402

SETTINGS = json.loads((main.HERE.parent/'settings.json').read_text())
NAME = 'made-up-8.640um-1.2m-116keV-masked.zarr'


def scan(folder, shape=(420, 380, 400), hole=None, seed=0):
    """A made-up scan in blocks of 128: smooth greys inside a cylinder, 0 around it."""
    root = Path(folder)/NAME
    root.parent.mkdir(parents=True, exist_ok=True)
    z, y, x = np.indices(shape, sparse=True)
    a = 120+60*np.sin(z/17+seed)*np.cos(y/23)+40*np.sin(x/11)
    a = np.where((y-190)**2+(x-200)**2 < 170**2, np.clip(a, 1, 255), 0).astype('u1')
    put(root, a, hole)
    return root, a


def put(root, a, hole=None, c=128):
    """Plain blocks, as the official volumes are stored."""
    (root/'0').mkdir(parents=True)
    (root/'0'/'.zarray').write_text(json.dumps(dict(zarr_format=2, shape=a.shape, chunks=[c]*3, dtype='|u1', fill_value=0, order='C', filters=None, dimension_separator='/', compressor=None)))
    for k in np.ndindex(*(-(-n//c) for n in a.shape)):
        if k != hole:
            own, full = a[tuple(slice(i*c, i*c+c) for i in k)], np.zeros((c,)*3, 'u1')
            full[tuple(slice(0, n) for n in own.shape)] = own
            f = root/'0'/'/'.join(map(str, k))
            f.parent.mkdir(parents=True, exist_ok=True)
            full.tofile(f)


def stand_in(cube, um, net, s, clock=None):
    """Instead of the method: an answer that depends on the place in the crop, so that a mistake in the blending shows."""
    if float((cube > 0).float().mean()) < s['least_known']:
        return None
    r = torch.linspace(.2, 1, len(cube))
    return cube.float()/255*r[:, None, None]*r.flip(0)[None, :, None]


def go(root, out, *more, run=stand_in):
    with mock.patch.object(network, 'load', return_value={}), mock.patch.object(route, 'run', run):
        return main.main([str(root), str(out), '--weights', 'none', '--device', 'cpu', *map(str, more)])


def direct(a, box, grids=None, inside=False, um=8.64):
    """The weighted mean worked out in the plainest way, in double precision."""
    edge, total, mass = 264, np.zeros(a.shape), np.zeros(a.shape)
    w = blend.triangle(edge).astype('f8')
    for c in blend.corners(grids or SETTINGS['grids'], a.shape, edge, box, inside):
        cube = np.zeros((edge,)*3, 'u1')
        own = a[tuple(slice(i, i+edge) for i in c)]
        cube[tuple(slice(0, n) for n in own.shape)] = own
        v = stand_in(torch.as_tensor(cube), um, None, SETTINGS)
        if v is None:
            continue
        at, part = tuple(slice(i, i+n) for i, n in zip(c, own.shape)), tuple(slice(0, n) for n in own.shape)
        total[at] += (w*v.numpy())[part]
        mass[at] += w[part]
    out = np.where(mass > 2e-3, total/np.maximum(mass, 1e-12)*255, 0)
    keep = np.zeros(a.shape, bool)
    keep[box[0]:box[1], box[2]:box[3], box[4]:box[5]] = True
    return np.where(keep, out, 0), np.where(keep, mass, 0)


def files(out):
    return {str(p.relative_to(out)): p.read_bytes() for p in (Path(out)/'0').rglob('*') if p.is_file()}


class Running(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)

    def read(self, out):
        g = zarr.open_group(str(out), mode='r')
        self.assertEqual(g.attrs['multiscales'][0]['datasets'][0]['coordinateTransformations'][0]['scale'], [8.64]*3)
        return np.asarray(g['0'][:])

    def same(self, got, want, mass):
        sure = (mass > 5e-3) | (mass == 0)
        self.assertLessEqual(np.abs(got.astype(float)-want)[sure].max(), .52+.3)

    def test_whole_volume_is_the_plain_weighted_mean(self):
        root, a = scan(self.d)
        self.assertEqual(go(root, self.d/'out'), 0)
        got = self.read(self.d/'out')
        self.assertEqual(got.shape, a.shape)
        self.same(got, *direct(a, [0, 420, 0, 380, 0, 400]))
        self.assertGreater(got.max(), 50)

    def test_a_range_is_cut_from_the_same_result(self):
        root, a = scan(self.d)
        go(root, self.d/'all')
        go(root, self.d/'some', '--z0', 100, '--z1', 333, '--y0', 30, '--x1', 301)
        whole, some = self.read(self.d/'all'), self.read(self.d/'some')
        self.assertTrue(np.array_equal(some[100:333, 30:, :301], whole[100:333, 30:, :301]))
        some[100:333, 30:, :301] = 0
        self.assertFalse(some.any())

    def test_inside_uses_no_voxel_beyond_the_range(self):
        root, a = scan(self.d)
        seen = []
        real = volume.Scan.crop
        with mock.patch.object(volume.Scan, 'crop', lambda q, lo, n: seen.append(lo) or real(q, lo, n)):
            go(root, self.d/'out', '--z0', 60, '--z1', 400, '--inside')
        self.assertTrue(seen and all(60 <= c[0] and c[0]+264 <= 400 for c in seen))
        self.same(self.read(self.d/'out'), *direct(a, [60, 400, 0, 380, 0, 400], inside=True))

    def test_stopped_anywhere_and_gone_on_gives_the_same_bytes(self):
        root, _ = scan(self.d)
        with mock.patch.object(main, 'TOWER', 3):
            go(root, self.d/'once')
            n = 0

            def stops(*k, **q):
                nonlocal n
                n += 1
                if n % 60 == 0:                                           # more than the three layers that are read again after a stop
                    main.signal.raise_signal(main.signal.SIGTERM)
                return stand_in(*k, **q)
            codes = []
            while not codes or codes[-1] == 3:
                codes.append(go(root, self.d/'often', run=stops))
                self.assertLess(len(codes), 20)
        self.assertGreater(len(codes), 2)
        self.assertEqual(files(self.d/'once'), files(self.d/'often'))

    def test_broken_off_without_warning(self):
        root, _ = scan(self.d)
        go(root, self.d/'once')
        n = 0

        def breaks(*k, **q):
            nonlocal n
            n += 1
            if n == 40:
                raise KeyboardInterrupt
            return stand_in(*k, **q)
        with self.assertRaises(KeyboardInterrupt):
            go(root, self.d/'again', run=breaks)
        self.assertEqual(go(root, self.d/'again'), 0)
        self.assertEqual(files(self.d/'once'), files(self.d/'again'))

    def test_several_crops_at_once_give_the_same_bytes(self):
        root, _ = scan(self.d)
        go(root, self.d/'one')
        go(root, self.d/'three', '--streams', 3)
        self.assertEqual(files(self.d/'one'), files(self.d/'three'))
        with self.assertRaisesRegex(SystemExit, 'leave out --streams'):
            go(root, self.d/'four', '--streams', 2, '--profile')

    def test_shared_between_cards(self):
        root, _ = scan(self.d)
        with mock.patch.object(main, 'TOWER', 2):
            go(root, self.d/'one')
            for i in (2, 1, 3):
                go(root, self.d/'three', '--part', f'{i}/3')
        self.assertEqual(files(self.d/'one'), files(self.d/'three'))

    def test_the_grid_is_an_input(self):
        root, a = scan(self.d)
        grids = [dict(origin=[0, 0, 0], step=[176]*3), dict(origin=[88, 88, 88], step=[176]*3), dict(origin=[0, 0, 0], step=[88, 176, 176])]
        f = self.d/'s.json'
        f.write_text(json.dumps(dict(SETTINGS, grids=grids)))
        go(root, self.d/'out', '--settings', f)
        self.same(self.read(self.d/'out'), *direct(a, [0, 420, 0, 380, 0, 400], grids))

    def test_a_missing_block_is_an_error_if_asked_for(self):
        root, _ = scan(self.d, hole=(1, 1, 1))
        with mock.patch('sys.stderr') as err:
            self.assertEqual(go(root, self.d/'a', '--missing', 'error'), 4)
        self.assertIn('Missing: Block (1, 1, 1)', ''.join(str(c.args[0]) for c in err.write.call_args_list))
        self.assertEqual(go(root, self.d/'b'), 0)

    def test_a_crop_that_fails_stops_the_run_and_keeps_what_is_complete(self):
        root, _ = scan(self.d)
        go(root, self.d/'once')
        n = 0

        def fails(*k, **q):
            nonlocal n
            n += 1
            if n >= 40:
                raise RuntimeError('made up')
            return stand_in(*k, **q)
        with mock.patch('sys.stderr') as err:
            self.assertEqual(go(root, self.d/'again', run=fails), 4)
        said = ''.join(str(c.args[0]) for c in err.write.call_args_list)
        self.assertIn('RuntimeError: made up', said)
        self.assertIn('Run the same command again', said)
        self.assertFalse((self.d/'again'/'finished.jsonl').exists())
        self.assertEqual(go(root, self.d/'again'), 0)
        self.assertEqual(files(self.d/'once'), files(self.d/'again'))

    def test_blocks_taken_as_empty_are_counted(self):
        whole, _ = scan(self.d/'full')
        self.assertEqual(go(whole, self.d/'w'), 0)
        self.assertEqual(json.loads((self.d/'w'/'finished.jsonl').read_text())['blocks_taken_as_empty'], 0)
        root, _ = scan(self.d, hole=(1, 1, 1))
        with mock.patch('sys.stderr') as err:
            self.assertEqual(go(root, self.d/'h'), 0)
        self.assertEqual(json.loads((self.d/'h'/'finished.jsonl').read_text())['blocks_taken_as_empty'], 1)
        self.assertIn('1 blocks of the scan were not in the volume', ''.join(str(c.args[0]) for c in err.write.call_args_list))

    def test_a_network_address_is_refused(self):
        for address in ('s3://bucket/v.zarr', 'https://example.org/v.zarr'):
            with self.assertRaisesRegex(SystemExit, 'network address'):
                volume.Scan(address)

    def test_a_run_begun_loosely_is_not_gone_on_with_strictly(self):
        root, _ = scan(self.d, hole=(1, 1, 1))
        self.assertEqual(go(root, self.d/'out'), 0)                        # the missing block was taken as empty
        with self.assertRaisesRegex(SystemExit, 'another missing'):
            go(root, self.d/'out', '--missing', 'error')
        whole, _ = scan(self.d/'full')
        self.assertEqual(go(whole, self.d/'strict', '--missing', 'error'), 0)
        self.assertEqual(go(whole, self.d/'strict', '--missing', 'error'), 0)
        with self.assertRaisesRegex(SystemExit, 'another missing'):
            go(whole, self.d/'strict')

    def test_a_volume_of_another_type_stops_at_once(self):
        root = self.d/'wide-8.640um.zarr'
        (root/'0').mkdir(parents=True)
        (root/'0'/'.zarray').write_text(json.dumps(dict(zarr_format=2, shape=[264]*3, chunks=[128]*3, dtype='<u2', fill_value=0, order='C', filters=None, dimension_separator='/', compressor=None)))
        with mock.patch.object(network, 'load') as load:
            with self.assertRaisesRegex(SystemExit, 'expected a volume of 8 bits with three axes, found uint16'):
                main.main([str(root), str(self.d/'out'), '--weights', 'none', '--device', 'cpu'])
        load.assert_not_called()
        self.assertFalse((self.d/'out').exists())

    def test_the_example_runs(self):
        sys.path.insert(0, str(main.HERE.parent))
        import example
        example.main(self.d/'example-8.640um.zarr')
        self.assertEqual(go(self.d/'example-8.640um.zarr', self.d/'ink', '--missing', 'error'), 0)
        self.assertEqual(json.loads((self.d/'ink'/'finished.jsonl').read_text())['crops'], 27)                  # corners 0, 88, 176 on each axis

    def test_the_readme_command_for_a_judged_region_on_a_volume_that_leaves_out_empty_blocks(self):
        """The organisers' volumes do not store empty blocks. The README's command (fill, the default) must run through; --missing error stops."""
        root, _ = scan(self.d, hole=(0, 0, 0))                             # the first crop of the range needs this block
        z0, z1 = 2*420//3, 420
        with mock.patch('sys.stderr') as err:
            self.assertEqual(go(root, self.d/'judged', '--z0', z0, '--z1', z1, '--streams', 3), 0)
        done = json.loads((self.d/'judged'/'finished.jsonl').read_text())
        self.assertEqual(done['blocks_taken_as_empty'], 1)
        self.assertGreater(done['read'], 0)
        said = ''.join(str(c.args[0]) for c in err.write.call_args_list)
        self.assertIn('leave out empty blocks, so a high count is normal', said)
        self.assertNotIn('use --missing error', said)
        with mock.patch('sys.stderr'):
            self.assertEqual(go(root, self.d/'strict', '--z0', z0, '--z1', z1, '--missing', 'error'), 4)

    def test_one_failing_tower_does_not_stop_the_others(self):
        root, _ = scan(self.d)
        with mock.patch.object(main, 'TOWER', 3):
            go(root, self.d/'once')

            def fails(cube, um, net, s, clock=None):
                if cube is not None and fails.first(cube):
                    raise RuntimeError('made up')
                return stand_in(cube, um, net, s, clock)
            first = {}

            def where(cube):                                               # the first crop that is asked for stands for the first tower
                k = bytes(cube.cpu().numpy()[::37, ::37, ::37])
                first.setdefault('k', k)
                return k == first['k']
            fails.first = where
            with mock.patch('sys.stderr') as err:
                self.assertEqual(go(root, self.d/'again', run=fails), 4)
            said = ''.join(str(c.args[0]) for c in err.write.call_args_list)
            self.assertIn('RuntimeError: made up', said)
            self.assertIn('Going on with the next tower', said)
            self.assertIn('towers did not finish', said)
            marks = list((self.d/'again'/'progress').iterdir())
            self.assertGreater(len(marks), 1)                              # the other towers were done
            self.assertFalse((self.d/'again'/'finished.jsonl').exists())
            self.assertEqual(go(root, self.d/'again'), 0)
        self.assertEqual(files(self.d/'once'), files(self.d/'again'))

    def test_a_full_disk_stops_at_once_and_blames_no_crop(self):
        root, _ = scan(self.d)
        real, n = volume.Ink.block, 0

        def full(self_, k, a):
            nonlocal n
            n += 1
            if n > 3:
                raise volume.Unwritable(28, f'{k}: No space left on device')
            return real(self_, k, a)
        with mock.patch.object(volume.Ink, 'block', full), mock.patch('sys.stderr') as err:
            self.assertEqual(go(root, self.d/'full'), 5)
        said = ''.join(str(c.args[0]) for c in err.write.call_args_list)
        self.assertIn('cannot be written', said)
        self.assertIn('No crop is at fault', said)
        self.assertEqual(go(root, self.d/'full'), 0)

    def test_a_failed_write_leaves_no_part(self):
        with mock.patch.object(volume.os, 'fsync', side_effect=OSError(28, 'No space left on device')):
            with self.assertRaisesRegex(volume.Unwritable, 'No space left'):
                volume.Ink.put(self.d/'a'/'f', b'x')
        self.assertEqual(list((self.d/'a').iterdir()), [])

    def test_a_volume_that_goes_away_stops_the_run(self):
        root, _ = scan(self.d)
        gone = self.d/'elsewhere'

        def moves(*k, **q):
            if root.exists():
                root.rename(gone)                                          # as an unmounted disk
            return stand_in(*k, **q)
        with self.assertRaisesRegex(SystemExit, 'is gone'):
            go(root, self.d/'out', run=moves)
        gone.rename(root)
        self.assertEqual(go(root, self.d/'out'), 0)
        go(root, self.d/'once')
        self.assertEqual(files(self.d/'once'), files(self.d/'out'))

    def test_an_empty_mark_counts_as_no_mark(self):
        root, _ = scan(self.d)
        go(root, self.d/'once')
        go(root, self.d/'again')
        for m in (self.d/'again'/'progress').iterdir():
            m.write_text('')                                               # as after a power cut
        self.assertEqual(go(root, self.d/'again'), 0)
        self.assertEqual(files(self.d/'once'), files(self.d/'again'))

    def test_run_json_records_the_numerics(self):
        root, _ = scan(self.d)
        go(root, self.d/'o')
        r = json.loads((self.d/'o'/'run.json').read_text())
        self.assertEqual((r['run']['tf32_convolutions'], r['run']['tf32_matmul'], r['run']['cudnn_deterministic']), (True, False, False))
        self.assertIn('cudnn', r['versions'])
        self.assertIn('driver', r['versions'])
        self.assertNotIn('centre', r['run'])

    def test_refusals(self):
        root, _ = scan(self.d)
        plain = self.d/'plain'
        plain.mkdir()
        root.rename(plain/'made.zarr')                                    # the same scan without a voxel size in its name
        with self.assertRaises(route.TooLarge):
            go(plain/'made.zarr', self.d/'a', '--voxel-um', 9.5)           # 264 voxels would be 2.508 mm
        self.assertFalse((self.d/'a').exists())
        (plain/'made.zarr').rename(root)
        with self.assertRaisesRegex(SystemExit, 'not clear'):
            go(root, self.d/'a', '--voxel-um', 9.5)                        # the name says 8.64: a conflict, refused before any size is checked
        self.assertFalse((self.d/'a').exists())
        go(root, self.d/'b', '--z1', 200)
        with self.assertRaisesRegex(SystemExit, 'another box'):
            go(root, self.d/'b', '--z1', 201)
        (self.d/'c').mkdir()
        (self.d/'c'/'mine.txt').write_text('x')
        with self.assertRaisesRegex(SystemExit, 'not empty'):
            go(root, self.d/'c')
        for bad in (('--z0', 300, '--z1', 300), ('--z1', 9999)):
            with self.assertRaisesRegex(SystemExit, 'not a range'):
                go(root, self.d/'d', *bad)
        f = self.d/'s.json'
        f.write_text(json.dumps(dict(SETTINGS, edge=289)))
        with self.assertRaisesRegex(ValueError, 'not those of this program'):
            go(root, self.d/'e', '--settings', f)


class Thinning(unittest.TestCase):
    def test_the_strongest_layer_in_full_then_less(self):
        """The strongest layer's own answer, in full up to 3 voxels from it, .8 at 6, .3 at 9, nothing further."""
        ok = torch.ones((21, 64, 64), dtype=torch.bool)
        a = torch.stack([torch.full((64, 64), .9*.6**abs(k-10)) for k in range(21)])           # declining, so that only layer 10 is a strongest one
        out = route.thin(a, ok)
        for k, w in ((0, 1.), (1, 1.), (2, .8), (3, .3), (4, 0.), (6, 0.)):
            self.assertTrue(torch.allclose(out[10+k], torch.full((64, 64), .9*w)), k)
            self.assertTrue(torch.equal(out[10+k], out[10-k]))

    def test_one_two_and_three_layers(self):
        """A crop with only one, two or three layers: the strongest keeps its answer, the others take it by WIDE."""
        for n in (1, 2, 3):
            ok = torch.ones((n, 8, 8), dtype=torch.bool)
            a = torch.stack([torch.full((8, 8), .9*.5**k) for k in range(n)])
            out = route.thin(a, ok)
            self.assertEqual(tuple(out.shape), (n, 8, 8))
            for k in range(n):
                self.assertTrue(torch.allclose(out[k], torch.full((8, 8), .9*route.WIDE[k])), (n, k))

    def test_unknown_places_stay_empty_and_silence_stays_silent(self):
        ok = torch.ones((9, 64, 64), dtype=torch.bool)
        ok[:, :, 32:] = False
        out = route.thin(torch.rand((9, 64, 64))*ok, ok)
        self.assertFalse(bool(out[:, :, 32:].any()))
        self.assertFalse(bool(route.thin(torch.zeros((9, 64, 64)), ok).any()))

    def test_only_these_settings_are_taken(self):
        route.check(SETTINGS)
        self.assertEqual(SETTINGS['thin'], 'wide')
        for other in (dict(thin='fade'), dict(thin='hard'), dict(thin=None), dict(fade_width=4.5), dict(mean=True), dict(gap=2.)):
            with self.assertRaisesRegex(ValueError, 'not those of this program'):
                route.check(dict(SETTINGS, **other))


class Parts(unittest.TestCase):
    def test_size_limit(self):
        route.allowed((264,)*3, 9.366)
        for shape, um in (((264,)*3, 9.47), ((289,)*3, 8.66), ((264, 264, 300), 8.64), ((264,)*3, None), ((264,)*3, True), ((264,)*3, 0)):
            with self.assertRaises(route.TooLarge):
                route.allowed(shape, um)

    def test_twenty_constructed_headers(self):
        """The team's twenty constructed headers (21 December 2026): two descriptions side by side, a level without a scale, nested Zarr 3 ones.
        'allow' must give the largest pitch declared; every other case must stop before any block is read."""
        def image(value):
            axes = [dict(name=k, type='space') for k in 'zyx']
            if value != 'factor':
                for a in axes:
                    a['unit'] = 'micrometer'
            data = dict(path='0')
            if value != 'missing':
                data['coordinateTransformations'] = [dict(type='scale', scale=[1 if value == 'factor' else 4.75 if value == 'twice' else value]*3)]
            m = dict(axes=axes, datasets=[data])
            if value == 'twice':
                m['coordinateTransformations'] = [dict(type='scale', scale=[2]*3)]
            return [m]
        cases = [  # name, Zarr format, top-level description, nested description, pitch in the name, --voxel-um, largest declared, expected
            ('legacy-safe', 2, 9.362, None, None, None, 9.362, 'allow'),
            ('legacy-over', 2, 9.5, None, None, None, 9.5, 'stop'),
            ('legacy-factor', 2, 'factor', None, 9.362, None, 9.362, 'allow'),
            ('ome-safe', 3, None, 9.362, None, None, 9.362, 'allow'),
            ('ome-over', 3, None, 9.5, None, None, 9.5, 'stop'),
            ('ome-matched', 3, None, 9.362, 9.362, 9.362, 9.362, 'allow'),
            ('ome-name', 3, None, 9.5, 9.362, None, 9.5, 'stop'),
            ('ome-manual', 3, None, 9.5, None, 9.362, 9.5, 'stop'),
            ('ome-product', 3, None, 'twice', 9.362, None, 9.5, 'stop'),
            ('other-name', 3, None, 9.362, 9.5, None, 9.5, 'stop'),
            ('two-equal', 3, 9.362, 9.362, None, None, 9.362, 'stop'),
            ('two-stale-top', 3, 9.362, 9.5, None, None, 9.5, 'stop'),
            ('two-stale-ome', 3, 9.5, 9.362, None, None, 9.5, 'stop'),
            ('two-factor', 3, 'factor', 9.5, 9.362, None, 9.5, 'stop'),
            ('two-product', 3, 9.362, 'twice', None, None, 9.5, 'stop'),
            ('two-margin', 3, 9.4696, 9.47, None, None, 9.47, 'stop'),
            ('ome-missing-scale', 3, None, 'missing', None, None, None, 'stop'),
            ('legacy-missing-scale', 2, 'missing', None, None, None, None, 'stop'),
            ('ome-factor', 3, None, 'factor', 9.362, None, 9.362, 'allow'),
            ('ome-factor-oversize', 3, None, 'factor', 9.5, None, 9.5, 'stop'),
        ]
        with tempfile.TemporaryDirectory() as d:
            for key, fmt, top, nested, name, given, largest, want in cases:
                path = Path(d)/key/('fixture.zarr' if name is None else f'fixture-{name}um.zarr')
                g = zarr.open_group(str(path), mode='w-', zarr_format=fmt)
                attrs = {}
                if top is not None:
                    attrs['multiscales'] = image(top)
                if nested is not None:
                    attrs['ome'] = dict(version='0.5', multiscales=image(nested))
                g.attrs.update(attrs)
                g.create_array('0', shape=(264,)*3, chunks=(128,)*3, dtype='uint8', fill_value=0, **(dict(dimension_names=('z', 'y', 'x')) if fmt == 3 else {}))
                s = volume.Scan(path)
                if want == 'allow':
                    self.assertAlmostEqual(volume.voxel_size(s, given), largest, places=9, msg=key)
                    route.allowed((route.EDGE,)*3, volume.voxel_size(s, given))
                else:
                    with self.assertRaises((volume.Pitch, route.TooLarge), msg=key):
                        route.allowed((route.EDGE,)*3, volume.voxel_size(s, given))
                self.assertEqual(s.blocks_read, 0, key)

    def test_voxel_size(self):
        """The cases of the team's pitch check (21 December 2026) and of the organisers' real volumes: each source of the pitch that
        exists must agree; unclear, unequal or unit-less pitches stop; the crop guard then refuses what is over 2.5 mm."""
        def ome(spacing, level='0', names='zyx', group=None, duplicate=False, unit='micrometer'):
            axes = [dict(name=k, type='space', **({} if unit is None else dict(unit=unit))) for k in names]
            data = ([] if level == '0' else [dict(path='0', coordinateTransformations=[dict(type='scale', scale=[8.64]*3)])])
            data.append(dict(path=level, coordinateTransformations=[dict(type='scale', scale=spacing)]))
            if duplicate:
                data.append(dict(path=level, coordinateTransformations=[dict(type='scale', scale=[9.362]*3)]))
            m = dict(axes=axes, datasets=data, version='0.4', name='made')
            if group is not None:
                m['coordinateTransformations'] = [dict(type='scale', scale=[group]*3)]
            return dict(multiscales=[m])
        plain, named = 'made.zarr', 'made-8.640um-masked.zarr'
        native = ome([8.64]*3)
        cases = [  # name, level, description, --voxel-um, expected micrometres or None for a refusal
            ('nominal', plain, '0', native, None, 8.64),
            ('outside_transfer', plain, '0', ome([9.362]*3), None, 9.362),
            ('agreeing', named, '0', native, 8.64, 8.64),
            ('override_only', plain, '0', {}, 8.64, 8.64),
            ('name_only', named, '0', {}, None, 8.64),
            ('absent', plain, '0', {}, None, None),
            ('override_oversize', plain, '0', {}, 9.5, None),
            ('metadata_oversize', plain, '0', ome([10]*3), None, None),
            ('selected_level', named, '1', ome([17.28]*3, level='1'), None, None),
            ('unequal_axes', named, '0', ome([10, 8.64, 8.64]), None, None),
            ('override_root', plain, '0', ome([10]*3), 8.64, None),
            ('override_level', named, '1', ome([17.28]*3, level='1'), 8.64, None),
            ('group_scale', named, '0', ome([8.64]*3, group=2), None, None),
            ('group_scale_plain', plain, '0', ome([8.64]*3, group=2), None, None),
            ('short_vector', plain, '0', ome([8.64]), None, None),
            ('axis_order', plain, '0', ome([8.64]*3, names='xyz'), None, None),
            ('duplicate_level', plain, '0', ome([8.64]*3, duplicate=True), None, None),
            ('transfer_class', named, '0', ome([9.362]*3), 8.64, None),
            ('real_volume_by_name', 'v-9.362um-1.2m-113keV-masked.zarr', '0', ome([1, 1, 1], unit=None), None, 9.362),
            ('real_volume_given', plain, '0', ome([1, 1, 1], unit=None), 8.64, 8.64),
            ('real_volume_agreeing', named, '0', ome([1, 1, 1], unit=None), 8.64, 8.64),
            ('real_volume_contrary', named, '0', ome([1, 1, 1], unit=None), 9.362, None),
            ('bare_one_alone', plain, '0', ome([1, 1, 1], unit=None), None, None),
            ('bare_factors', named, '0', ome([2, 2, 2], unit=None), None, None),
            ('bare_coarser_level', named, '1', ome([1, 1, 1], level='1', unit=None), 8.64, None),
            ('nanometres', plain, '0', ome([8640]*3, unit='nanometer'), None, 8.64),
            ('unknown_unit', plain, '0', ome([8.64]*3, unit='parsec'), None, None),
            ('zero_given', named, '0', {}, 0., None),
            ('two_names', 'made-8.640um-9.362um.zarr', '0', {}, None, None),
            ('ome_0_5', plain, '0', dict(ome=native), None, 8.64),
            ('ome_0_5_conflict', plain, '0', dict(ome=ome([9.6]*3)), 8.64, None),
            ('near_the_edge', plain, '0', ome([9.4696, 9.47, 9.4696]), None, None),
            ('near_the_edge_by_two_sources', plain, '0', ome([9.4696]*3), 9.47, None),
            ('nanometres_unequal', plain, '0', ome([8640, 8640.4, 8640], unit='nanometer'), None, 8.6404),
        ]
        with tempfile.TemporaryDirectory() as d:
            for key, name, level, meta, given, want in cases:
                root = Path(d)/key/name
                for which in sorted({'0', level}):
                    (root/which).mkdir(parents=True)
                    (root/which/'.zarray').write_text(json.dumps(dict(zarr_format=2, shape=[264]*3, chunks=[128]*3, dtype='|u1', compressor=None, filters=None, fill_value=0, order='C', dimension_separator='/')))
                (root/'.zgroup').write_text('{"zarr_format": 2}')
                (root/'.zattrs').write_text(json.dumps(meta))
                s = volume.Scan(root, level)
                if key in ('near_the_edge', 'near_the_edge_by_two_sources', 'override_oversize', 'metadata_oversize', 'selected_level'):
                    with self.assertRaises(route.TooLarge, msg=key):
                        route.allowed((route.EDGE,)*3, volume.voxel_size(s, given))
                elif want is None:
                    with self.assertRaises((SystemExit, route.TooLarge), msg=key):
                        route.allowed((route.EDGE,)*3, volume.voxel_size(s, given))
                else:
                    self.assertAlmostEqual(volume.voxel_size(s, given), want, places=9, msg=key)
                    route.allowed((route.EDGE,)*3, volume.voxel_size(s, given))
                self.assertEqual(s.blocks_read, 0, key)
            self.assertEqual(volume.pitch(volume.Scan(Path(d)/'agreeing'/named), 8.64), (8.64, 'description+name+--voxel-um'))
            self.assertEqual(volume.pitch(volume.Scan(Path(d)/'real_volume_by_name'/'v-9.362um-1.2m-113keV-masked.zarr'))[1], 'name')
            broken = Path(d)/'broken'/plain
            (broken/'0').mkdir(parents=True)
            (broken/'0'/'.zarray').write_text((Path(d)/'nominal'/plain/'0'/'.zarray').read_text())
            (broken/'.zgroup').write_text('{"zarr_format": 2}')
            (broken/'.zattrs').write_text('{not json')
            with self.assertRaisesRegex(SystemExit, 'voxel size'):
                volume.voxel_size(volume.Scan(broken), 8.64)

    def test_weights_must_be_the_pinned_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/'w.pth'
            f.write_bytes(b'something else')
            with self.assertRaisesRegex(SystemExit, 'not the pinned'):
                network.load(f, '0'*64, 'cpu')

    def test_wrong_crops(self):
        s = SETTINGS
        for cube in (torch.zeros((264, 264, 263), dtype=torch.uint8), torch.zeros((264,)*3)):
            with self.assertRaises(ValueError):
                route.run(cube, 8.64, {}, s)
        self.assertIsNone(route.run(torch.zeros((264,)*3, dtype=torch.uint8), 8.64, {}, s))

    def test_sum_and_weight_use_the_same_whole_numbers(self):
        w = blend.whole(264)
        self.assertTrue(np.array_equal(blend.Blocks([(0, 0, 0)], 264, 88, lambda k: True).weight, w))
        self.assertLessEqual(abs(int(w.max())-blend.ONE*(1-.5/132)**3), 1)            # the triangle is worked out in 32 bits

    def test_whole_numbers_cannot_run_over(self):
        self.assertLess(8*27*blend.ONE, 2**32)                             # eight fine grids on top of each other


if __name__ == '__main__':
    unittest.main()
