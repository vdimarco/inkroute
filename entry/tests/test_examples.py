"""The two example programs as a reader starts them: with a name, without one, with --help, and on a folder that is there already."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent.parent


def run(program, *words, cwd):
    r = subprocess.run([sys.executable, '-B', str(HERE/program), *words], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


class Examples(unittest.TestCase):
    def test_both(self):
        for program, name in (('example.py', 'a.zarr'), ('example_segment.py', 'a.tifxyz')):
            with self.subTest(program), tempfile.TemporaryDirectory() as t:
                code, out, err = run(program, cwd=t)
                self.assertEqual(code, 2)
                self.assertIn('usage:', err)
                self.assertNotIn('Traceback', err)
                code, out, err = run(program, '--help', cwd=t)
                self.assertEqual((code, err), (0, ''))
                self.assertIn(name.split('.')[1], out)
                self.assertEqual(list(Path(t).iterdir()), [], 'nothing may be written yet')
                code, out, err = run(program, name, cwd=t)
                self.assertEqual((code, err), (0, ''))
                self.assertTrue(out.startswith(name+' '), out)
                before = {f: hashlib.sha256(f.read_bytes()).hexdigest() for f in Path(t).rglob('*') if f.is_file()}
                self.assertTrue(before)
                code, out, err = run(program, name, cwd=t)
                self.assertEqual((code, err.strip()), (1, f'STOP: {name} exists'))
                self.assertEqual(before, {f: hashlib.sha256(f.read_bytes()).hexdigest() for f in Path(t).rglob('*') if f.is_file()})


if __name__ == '__main__':
    unittest.main()
