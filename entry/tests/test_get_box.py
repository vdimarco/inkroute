"""Tests of get_box.py against a made-up server on this computer; no network, no scroll data, no card.     python tests/test_get_box.py

The server holds a made-up scan of 5 x 4 x 3 blocks of 16 voxels. It can leave blocks out, break them, answer with errors, cut the line and be slow."""
import contextlib
import hashlib
import http.server
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import get_box                                                             # noqa: E402
from inkroute import volume                                                # noqa: E402

PATH = 'PHercTest/volumes/20990101000000-9.366um-made-up.zarr'
ADDRESS = f's3://{get_box.NAME}/{PATH}'
SHAPE, C = (72, 60, 48), 16                                                # the last blocks of z and y reach past the end
BOX = [16, 64, 0, 48, 16, 48]                                              # 3 x 3 x 2 = 18 blocks
EMPTY = {'1/0/1', '3/2/2'}                                                 # both inside BOX, left out of the store
ZARRAY = dict(shape=list(SHAPE), chunks=[C]*3, dtype='|u1', fill_value=0, order='C', filters=None, dimension_separator='/', compressor=None, zarr_format=2)


class Server(http.server.ThreadingHTTPServer):
    """files: what is stored. fault: path -> (kind, how many times). seen: every request."""
    daemon_threads = True

    def __init__(self):
        super().__init__(('127.0.0.1', 0), Handler)
        self.files, self.fault, self.seen, self.delay = {}, {}, [], 0.
        self.scan = np.random.default_rng(1).integers(1, 256, SHAPE, 'u1')
        for k in np.ndindex(*(-(-n//C) for n in SHAPE)):
            name, own = '/'.join(map(str, k)), self.scan[tuple(slice(i*C, i*C+C) for i in k)]
            if name in EMPTY:
                own[:] = 0
                continue
            b = np.zeros((C,)*3, 'u1')
            b[tuple(slice(0, n) for n in own.shape)] = own
            self.files[f'0/{name}'] = b.tobytes()
        self.files['0/.zarray'] = json.dumps(ZARRAY).encode()
        self.files['.zgroup'] = b'{"zarr_format": 2}'
        self.url = f'http://127.0.0.1:{self.server_address[1]}'
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def handle_error(self, request, client_address):
        pass                                                               # lines that a test cuts on purpose

    def got(self, method):
        return [p for m, p in self.seen if m == method and not p.split('/')[-1].startswith('.')]


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_HEAD(self):
        self.answer(False)

    def do_GET(self):
        self.answer(True)

    def answer(self, send):
        s, name = self.server, self.path.removeprefix(f'/{PATH}/')
        s.seen.append((self.command, name))
        time.sleep(s.delay if send else 0)
        kind, left = s.fault.get((self.command, name), (None, 0))
        if left:
            s.fault[self.command, name] = kind, left-1
        else:
            kind = None
        body = s.files.get(name)
        if isinstance(kind, int):
            self.send_response(kind)
            if kind in (301, 302, 307):
                self.send_header('Location', f'{s.url}/{PATH}/0/2/0/1')
            self.send_header('Content-Length', '0')
            return self.end_headers()
        if kind == 'cut':
            return self.connection.close()
        if body is None:
            self.send_response(404)
            self.send_header('Content-Length', '0')
            return self.end_headers()
        tag = hashlib.md5(body).hexdigest()
        self.send_response(200)
        self.send_header('ETag', '"other"' if kind == 'no md5' else f'"{tag}"')
        self.send_header('Content-Length', str(len(body)+(5 if kind == 'odd size' else 0)))
        self.end_headers()
        if send:
            self.wfile.write(body[:100] if kind == 'short' else bytes([body[0] ^ 1])+body[1:] if kind == 'broken' else body)


class Base(unittest.TestCase):
    def setUp(self):
        self.s = Server()
        self.addCleanup(self.s.server_close)
        self.addCleanup(self.s.shutdown)
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)/'new'/'scans'
        self.root = self.dir/PATH.split('/')[-1]
        for p in (mock.patch.object(get_box, 'BUCKET', self.s.url), mock.patch.object(get_box, 'WAIT', .001)):
            p.start()
            self.addCleanup(p.stop)

    def run_it(self, *more, box=BOX):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            get_box.main([ADDRESS, str(self.dir), '--box', *map(str, box), *more])
        return out.getvalue()

    def stops(self, words, *more, box=BOX):
        with self.assertRaises(SystemExit) as e:
            self.run_it(*more, box=box)
        self.assertTrue(str(e.exception).startswith('STOP: '), e.exception)
        self.assertIn(words, str(e.exception))
        self.assertFalse((self.root/'0/.zarray').exists(), 'inkroute could open an unfinished copy')
        return str(e.exception)

    def stored(self):
        return {str(f.relative_to(self.root/'0')) for f in (self.root/'0').rglob('*') if f.is_file() and not f.name.startswith('.')}


class Address(unittest.TestCase):
    def test_only_the_bucket(self):
        path = 'PHerc0841/volumes/20250821151531-9.366um-1.2m-113keV-masked.zarr'
        for form in get_box.FORMS:
            self.assertEqual(get_box.scan_path(form+path), path)
            self.assertEqual(get_box.scan_path(form+path+'/'), path)
        b = f'https://{get_box.NAME}'
        for bad in (path, f's3://other-bucket/{path}', f's3://{get_box.NAME}-2/{path}', f'http://{get_box.NAME}.s3.us-east-1.amazonaws.com/{path}',
                    f'{b}.s3.us-east-1.amazonaws.com.example.org/{path}', f'{b}.s3.us-east-1.amazonaws.com@example.org/{path}',
                    f'{b}.s3.us-east-1.amazonaws.com:8000/{path}', f'https://example.org/{b}/{path}', f's3://{get_box.NAME}/../x/{path}',
                    f's3://{get_box.NAME}/a/./{path}', f's3://{get_box.NAME}//{path}', f's3://{get_box.NAME}/{path}?x=1', f's3://{get_box.NAME}/{path}#x',
                    f's3://{get_box.NAME}/%2e%2e/{path}', f's3://{get_box.NAME}/PHerc0841/volumes/', f's3://{get_box.NAME}/{path}\n', '', 'file:///etc/passwd'):
            with self.subTest(bad), self.assertRaises(SystemExit) as e:
                get_box.scan_path(bad)
            self.assertIn('is not a scan in the open data', str(e.exception))

    def test_the_real_bucket_is_https(self):
        self.assertEqual(get_box.BUCKET, 'https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com')


class Fetch(Base):
    def test_size_first_and_no_download_without_go(self):
        out = self.run_it()
        self.assertIn(f'TO DOWNLOAD: {16*C**3/1e6:.1f} MB in 16 blocks. Already here and right: 0. Empty, not in the bucket: 2.', out)
        self.assertEqual(self.s.got('GET'), [])
        self.assertFalse(self.dir.exists())

    def test_size_is_said_before_the_first_block(self):
        class Out(io.StringIO):
            def write(me, text):
                if 'TO DOWNLOAD' in text:
                    me.before = len(self.s.got('GET'))
                return super().write(text)
        out = Out()
        with contextlib.redirect_stdout(out):
            get_box.main([ADDRESS, str(self.dir), '--box', *map(str, BOX), '--go'])
        self.assertEqual(out.before, 0)
        self.assertEqual(len(self.s.got('GET')), 16)

    def test_missing_block_is_empty_and_inkroute_reads_the_copy(self):
        out = self.run_it('--go')
        self.assertIn('DONE', out)
        self.assertIn('2 are empty there', out)
        names = set(get_box.blocks(BOX, SHAPE, [C]*3, False))
        self.assertEqual(self.stored(), names-EMPTY)
        for k in names-EMPTY:
            self.assertEqual((self.root/'0'/k).read_bytes(), self.s.files[f'0/{k}'])
        scan = volume.Scan(self.root)
        cut = tuple(slice(a, b) for a, b in zip(BOX[::2], BOX[1::2]))
        got = scan.crop((0, 0, 0), 80)[tuple(slice(0, n) for n in SHAPE)][cut]
        np.testing.assert_array_equal(got, self.s.scan[cut])
        self.assertTrue({(1, 0, 1), (3, 2, 2)} <= scan.absent)
        self.assertEqual(volume.pitch(scan)[0], 9.366)
        self.assertEqual([p for p in self.root.rglob('*.part')], [])

    def test_blocks_at_the_edge_and_around(self):
        self.assertEqual(get_box.blocks([64, 72, 48, 60, 0, 1], SHAPE, [C]*3, False), ['4/3/0'])
        self.assertEqual(get_box.blocks([15, 17, 0, 16, 0, 16], SHAPE, [C]*3, False), ['0/0/0', '1/0/0'])
        n = [2000]*3
        far = get_box.blocks([1000, 1001, 400, 401, 0, 1], n, [128]*3, True)
        z, y, x = (sorted({int(k.split('/')[i]) for k in far}) for i in range(3))
        self.assertEqual((z[0], z[-1]), ((1000-263)//128, (1000+263)//128))
        self.assertEqual((y[0], y[-1]), ((400-263)//128, (400+263)//128))
        self.assertEqual((x[0], x[-1]), (0, 263//128))
        self.assertEqual(len(far), len(z)*len(y)*len(x))

    def test_box_outside_or_too_large(self):
        for box in ([0, 73, 0, 16, 0, 16], [-1, 16, 0, 16, 0, 16], [16, 16, 0, 16, 0, 16], [32, 16, 0, 16, 0, 16]):
            self.stops('does not lie inside the scan', '--go', box=box)
        with mock.patch.object(get_box, 'MOST', 17):
            self.stops('touches 18 blocks', '--go')
        self.assertEqual(self.s.got('HEAD')+self.s.got('GET'), [])

    def test_no_such_scan_and_other_layouts(self):
        for change in (dict(dtype='<u2'), dict(compressor=dict(id='blosc')), dict(dimension_separator='.'), dict(fill_value=7), dict(chunks=[C, C]), dict(order='F')):
            self.s.files['0/.zarray'] = json.dumps({**ZARRAY, **change}).encode()
            self.stops('not stored as this program expects', '--go')
        del self.s.files['0/.zarray']
        self.stops('there is no scan at', '--go')

    def test_full_disk(self):
        with mock.patch.object(get_box.shutil, 'disk_usage', return_value=mock.Mock(free=1000)):
            self.stops('not enough room', '--go')
        self.assertEqual(self.s.got('GET'), [])

    def test_slow(self):
        begin = time.monotonic()
        self.run_it('--go', '--slow', str(16*C**3/1e6/.5))
        self.assertGreater(time.monotonic()-begin, .45)


class Errors(Base):
    def test_no_error_counts_as_empty(self):
        """Every fault but 404, for the question about the size and for the block itself, also when the block is one that is really empty."""
        for method, name in (('HEAD', '0/2/1/1'), ('HEAD', '0/1/0/1'), ('GET', '0/2/1/1')):
            for kind in (400, 401, 403, 410, 416, 429, 500, 503, 204, 301, 302, 307, 'cut'):
                with self.subTest(method=method, name=name, kind=kind):
                    self.s.fault = {(method, name): (kind, 99)}
                    words = self.stops(name, '--go')
                    self.assertIn('Nothing was taken as empty', words)
                    if kind == 503:
                        self.assertIn('503', words)

    def test_a_short_fault_is_tried_again(self):
        self.s.fault = {('HEAD', '0/2/1/1'): (503, 2), ('GET', '0/2/1/1'): ('cut', 2), ('GET', '0/2/2/1'): ('broken', 1), ('GET', '0/2/0/1'): ('short', 1)}
        self.assertIn('DONE', self.run_it('--go'))
        self.assertEqual((self.root/'0/2/2/1').read_bytes(), self.s.files['0/2/2/1'])

    def test_refusals_are_not_repeated(self):
        self.s.fault = {('HEAD', '0/2/1/1'): (403, 99)}
        self.stops('403', '--go')
        self.assertEqual(self.s.got('HEAD').count('0/2/1/1'), 1)

    def test_broken_block(self):
        for kind in ('broken', 'short'):
            with self.subTest(kind):
                self.s.fault = {('GET', '0/2/1/1'): (kind, 99)}
                self.stops('0/2/1/1', '--go')
                self.assertNotIn('2/1/1', self.stored())

    def test_block_that_cannot_be_checked(self):
        for kind, words in (('no md5', 'cannot be checked'), ('odd size', 'cannot be checked')):
            self.s.fault = {('HEAD', '0/2/1/1'): (kind, 99)}
            self.stops(words, '--go')

    def test_block_that_vanishes_or_changes(self):
        self.s.fault = {('GET', '0/2/1/1'): (404, 99)}
        self.assertIn('not taken as empty', self.stops('not found now', '--go'))
        self.s.fault = {('GET', '0/2/1/1'): ('no md5', 99)}
        self.stops('changed in the bucket', '--go')

    def test_nobody_answers(self):
        with mock.patch.object(get_box, 'BUCKET', 'http://127.0.0.1:9'):
            self.assertIn('Nothing was taken as empty', self.stops('0/.zarray', '--go'))


class GoOn(Base):
    def test_kill_and_go_on(self):
        self.s.delay = .05
        with (self.dir.parent.parent/'log').open('w') as log:
            p = subprocess.Popen([sys.executable, '-B', __file__, '--child', self.s.url, str(self.dir)], stdout=log)
            try:
                until = time.monotonic()+60
                while len(self.s.got('GET')) < 6 and time.monotonic() < until and p.poll() is None:
                    time.sleep(.005)
                self.assertIsNone(p.poll())
            finally:
                os.kill(p.pid, signal.SIGKILL)
                p.wait()
        self.s.delay, first = 0., self.stored()
        whole = {k for k in first if not k.endswith('.part')}
        self.assertTrue(4 <= len(whole) < 16, len(whole))
        self.assertFalse((self.root/'0/.zarray').exists())
        self.s.seen.clear()
        out = self.run_it('--go')
        self.assertIn(f'in {16-len(whole)} blocks. Already here and right: {len(whole)}.', out)
        self.assertEqual({p[2:] for p in self.s.got('GET')}, set(get_box.blocks(BOX, SHAPE, [C]*3, False))-EMPTY-whole)
        for k in self.stored():
            self.assertEqual((self.root/'0'/k).read_bytes(), self.s.files[f'0/{k}'])
        self.assertEqual(len(self.stored()), 16)

    def test_second_run_fetches_nothing(self):
        self.run_it('--go')
        self.s.seen.clear()
        self.assertIn('TO DOWNLOAD: 0.0 MB in 0 blocks. Already here and right: 16.', self.run_it('--go'))
        self.assertEqual(self.s.got('GET'), [])

    def test_damaged_and_shortened_blocks_here_are_fetched_again(self):
        self.run_it('--go')
        a, b = self.root/'0/2/1/1', self.root/'0/2/2/1'
        a.write_bytes(bytes(C**3))
        b.write_bytes(b.read_bytes()[:-1])
        self.s.seen.clear()
        self.assertIn('2 blocks here are broken', self.run_it('--go'))
        self.assertEqual(sorted(self.s.got('GET')), ['0/2/1/1', '0/2/2/1'])
        for f in (a, b):
            self.assertEqual(f.read_bytes(), self.s.files[str(f.relative_to(self.root))])

    def test_a_second_box_that_stops_closes_the_copy(self):
        self.run_it('--go')
        self.s.fault = {('GET', '0/0/0/0'): (500, 99)}
        self.stops('0/0/0/0', '--go', box=[0, 16, 0, 16, 0, 16])
        self.s.fault = {}
        self.run_it('--go', box=[0, 16, 0, 16, 0, 16])
        self.assertEqual(len(self.stored()), 17)
        self.assertTrue((self.root/'0/.zarray').is_file())

    def test_a_block_here_that_the_bucket_does_not_have(self):
        get_box.put(self.root/'0/1/0/1', bytes(C**3))
        self.stops('has no such block', '--go')

    def test_another_scan_in_the_folder(self):
        get_box.put(self.root/'0/.zarray', b'{}')
        with self.assertRaises(SystemExit) as e:
            self.run_it('--go')
        self.assertIn('holds another scan', str(e.exception))
        self.assertEqual((self.root/'0/.zarray').read_bytes(), b'{}')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--child']:                                       # the run that test_kill_and_go_on kills
        get_box.BUCKET = sys.argv[2]
        get_box.main([ADDRESS, sys.argv[3], '--box', *map(str, BOX), '--go'])
    else:
        unittest.main()
