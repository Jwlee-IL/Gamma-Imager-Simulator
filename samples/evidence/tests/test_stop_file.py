"""No simulation, subprocess, deletion, or git mutation."""
import unittest
from unittest import mock
import io
import contextlib
from pathlib import Path
import sys
from types import SimpleNamespace
import threading
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_seeds as driver
import os
import atexit
import shutil
import tempfile

_WORK = []


def make_work():
    # A fresh folder under the platform's temp directory (CI runs on Linux, where TEMP is not set); removed at exit.
    path = Path(tempfile.mkdtemp(prefix='gcam-evidence-stop-'))
    _WORK.append(path)
    return path


@atexit.register
def _remove_work():
    for path in _WORK:
        shutil.rmtree(path, ignore_errors=True)

class StopFileTests(unittest.TestCase):

    def test_main_reports_stop_exit_code_and_keeps_index(self):
        work = make_work()
        capture = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(capture))
        import json
        manifest = work / 'manifest.json'
        seeds = work / 'seeds.json'
        manifest.write_text(json.dumps({'families': [{'id': 'x', 'kind': 'probe', 'seeds': 'S', 'n': 3}], 'config_sha256': {}}))
        seeds.write_text(json.dumps({'S': [11, 29, 47]}))
        self.enterContext(mock.patch.object(sys, 'argv', ['driver', '--out', str(work), '--manifest', str(manifest), '--seed-file', str(seeds), '--probe', sys.executable, '--stop-file', 'stop']))
        self.enterContext(mock.patch.object(driver.pv, 'prepare', lambda *a: {'x': {'Source': {}, 'Files': {}}}))
        self.enterContext(mock.patch.object(driver, 'execute_jobs', lambda *a: (0, 2, True)))
        self.assertEqual(driver.main(), 3)
        self.assertIn('stopped by stop; resume with the same command', capture.getvalue())
        index = json.loads((work / 'run-info.json').read_text())
        self.assertEqual(index['jobs'], 3)
        self.assertEqual(index['families'], ['x'])
        self.assertEqual(len(index['Sources']), 1)

    def test_stop_drains_running_jobs_and_resumes(self):
        stop = threading.Event()
        running = threading.Barrier(2)
        completed = set()
        executed = []

        def fake(fam, seed, *args):
            if seed in completed:
                return f'skip x {seed}'
            executed.append(seed)
            if seed <= 2:
                running.wait(timeout=5)
                stop.set()
            completed.add(seed)
            return f'ok x {seed}'
        self.enterContext(mock.patch.object(driver, 'run_one', fake))
        self.enterContext(mock.patch.object(Path, 'exists', lambda p: stop.is_set()))
        args = SimpleNamespace(stop_file='stop', jobs=2, out='unused', python='unused', force=False)
        jobs = [({'id': 'x'}, i) for i in range(1, 6)]
        self.assertEqual(driver.execute_jobs(jobs, args, {'x': {}}), (0, 2, True))
        self.assertEqual(completed, {1, 2})
        stop.clear()
        self.assertEqual(driver.execute_jobs(jobs, args, {'x': {}}), (0, 5, False))
        self.assertEqual(sorted(executed), [1, 2, 3, 4, 5])
