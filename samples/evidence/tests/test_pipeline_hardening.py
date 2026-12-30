"""Synthetic pipeline boundaries and exclusion ledgers, with retained temporary fixtures."""
import unittest
from unittest import mock
import math
import io
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import atexit
import shutil
import tempfile
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'ambient'))
import aggregate as agg
import cascade_fit
import run_seeds
spec = importlib.util.spec_from_file_location('aggregate_csco', HERE / 'ambient/aggregate_csco.py')
csco = importlib.util.module_from_spec(spec)
spec.loader.exec_module(csco)

_WORK = []


def make_work():
    # A fresh folder under the platform's temp directory (CI runs on Linux, where TEMP is not set); removed at exit.
    path = Path(tempfile.mkdtemp(prefix='gcam-evidence-pipeline-'))
    _WORK.append(path)
    return path


@atexit.register
def _remove_work():
    for path in _WORK:
        shutil.rmtree(path, ignore_errors=True)

def cli(work, tag, stdout='', csv_text=None):
    (work / 'samples').mkdir(exist_ok=True)
    (work / 'stdout.txt').write_text(stdout, encoding='utf-8')
    if csv_text:
        (work / 'samples/noise.csv').write_text(csv_text, encoding='utf-8')
    e = agg.Ensemble()
    agg.parse_cli(e, tag, 17, work)
    return e

class PipelineHardeningTests(unittest.TestCase):

    def test_01_mixediso_only_table_rows(self):
        work = make_work()
        e = cli(work, 'mixediso', 'scene (4,0) + (-5,3) (Co ACTIVITY ×8)\n  true (x,y)      matched peak (x,y)      error\n  -------------   -------------------    -------\n  (4.0,0.0)      (-1.0,3.0)           5.83mm\n')
        self.assertEqual(list(e.d), ['mixediso/match3/error'])
        self.assertEqual(e.get('mixediso/match3/error'), {17: 5.83})

    def test_02_legacy_gate_is_ambiguous_but_roundtrip_is_decisive(self):
        work = make_work()
        e = cli(work, 'noise', csv_text='source,detected_counts,rms_error_mm\ncentered,50,0.800\ncentered,100,1.000\ncentered,250,0.9996\n')
        agg.derive(e)
        self.assertEqual(e.get('noise/submm_ambiguous/100'), {17: 1})
        self.assertEqual(e.get('noise/submm/100'), {})
        self.assertEqual(e.get('noise/submm/250'), {17: 1})
        self.assertEqual(e.get('noise/submm_ambiguous/250'), {17: 0})

    def test_03_exclusions_and_identical_duplicates_are_counted(self):
        e = agg.Ensemble()
        for v in ['oops', 'NaN', 'inf', 3, 3]:
            e.add('x', 17, v)
        self.assertEqual(getattr(e, 'ledger', None), {'x': {'attempted': 5, 'accepted': 1, 'unparseable': 1, 'non_finite': 2, 'identical_duplicate': 1}})

    def test_03_conflicting_duplicates_are_refused(self):
        e = agg.Ensemble()
        e.add('x', 17, 3)
        with self.assertRaisesRegex(SystemExit, 'conflicting duplicate'):
            e.add('x', 17, 4)

    def test_03_ledger_is_in_json_and_publication_case1(self):
        publish = False
        work = make_work()
        manifest = {'families': [], 'config_sha256': {}}
        seeds = {'O128': [17, 23]}
        (work / 'manifest.json').write_text(json.dumps(manifest))
        (work / 'seeds.json').write_text(json.dumps(seeds))
        args = ['aggregate', '--runs', 'unused', '--json', str(work / 'summary.json')]
        if publish:
            args += ['--write-results']
        self.enterContext(mock.patch.object(sys, 'argv', args))
        self.enterContext(mock.patch.object(agg, 'HERE', work))
        self.enterContext(mock.patch.object(agg, 'QUOTED', []))
        self.enterContext(mock.patch.object(agg, 'check_complete', lambda *a: {'x': ({'kind': 'cli', 'seeds': 'O128'}, [(17, work)])}))
        self.enterContext(mock.patch.object(agg.pv, 'from_selected', lambda *a: {}))
        self.enterContext(mock.patch.object(agg.pv, 'summary_provenance', lambda *a: {}))

        def populate(e, *a):
            for value in [8, 'not a number', float('nan'), 8]:
                e.add('x/value', 17, value)
        self.enterContext(mock.patch.object(agg, 'parse_cli', populate))
        captured = {}
        self.enterContext(mock.patch.object(agg.pv, 'publish', lambda outputs, *a: captured.update(outputs)))
        self.assertEqual(agg.main(), 0)
        expected = [{'key': 'x/value', 'reason': reason, 'count': count} for reason, count in [('accepted', 1), ('attempted', 4), ('identical_duplicate', 1), ('non_finite', 1), ('unparseable', 1)]]
        summary = json.loads(captured[work / 'summary.json'])
        self.assertEqual(summary['CountLedger'], expected)
        self.assertEqual(summary['Metrics'][0]['N'], 1)
        self.assertIs(summary['Metrics'][0]['sd'], None)
        if publish:
            import csv
            import io
            rows = list(csv.DictReader(io.StringIO(captured[work / 'results/aggregate_exclusions.csv'].decode())))
            self.assertEqual(rows, [dict(r, count=str(r['count'])) for r in expected])

    def test_03_ledger_is_in_json_and_publication_case2(self):
        publish = True
        work = make_work()
        manifest = {'families': [], 'config_sha256': {}}
        seeds = {'O128': [17, 23]}
        (work / 'manifest.json').write_text(json.dumps(manifest))
        (work / 'seeds.json').write_text(json.dumps(seeds))
        args = ['aggregate', '--runs', 'unused', '--json', str(work / 'summary.json')]
        if publish:
            args += ['--write-results']
        self.enterContext(mock.patch.object(sys, 'argv', args))
        self.enterContext(mock.patch.object(agg, 'HERE', work))
        self.enterContext(mock.patch.object(agg, 'QUOTED', []))
        self.enterContext(mock.patch.object(agg, 'check_complete', lambda *a: {'x': ({'kind': 'cli', 'seeds': 'O128'}, [(17, work)])}))
        self.enterContext(mock.patch.object(agg.pv, 'from_selected', lambda *a: {}))
        self.enterContext(mock.patch.object(agg.pv, 'summary_provenance', lambda *a: {}))

        def populate(e, *a):
            for value in [8, 'not a number', float('nan'), 8]:
                e.add('x/value', 17, value)
        self.enterContext(mock.patch.object(agg, 'parse_cli', populate))
        captured = {}
        self.enterContext(mock.patch.object(agg.pv, 'publish', lambda outputs, *a: captured.update(outputs)))
        self.assertEqual(agg.main(), 0)
        expected = [{'key': 'x/value', 'reason': reason, 'count': count} for reason, count in [('accepted', 1), ('attempted', 4), ('identical_duplicate', 1), ('non_finite', 1), ('unparseable', 1)]]
        summary = json.loads(captured[work / 'summary.json'])
        self.assertEqual(summary['CountLedger'], expected)
        self.assertEqual(summary['Metrics'][0]['N'], 1)
        self.assertIs(summary['Metrics'][0]['sd'], None)
        if publish:
            import csv
            import io
            rows = list(csv.DictReader(io.StringIO(captured[work / 'results/aggregate_exclusions.csv'].decode())))
            self.assertEqual(rows, [dict(r, count=str(r['count'])) for r in expected])

    def test_04_sd_requires_two_independent_samples(self):
        e = agg.Ensemble()
        e.add('one', 17, 8)
        e.add('three', 17, 2)
        e.add('three', 23, 6)
        e.add('three', 31, 10)
        rows = {r['key']: r for r, _ in agg.summarise(e, lambda _: [17, 23, 31])}
        self.assertIs(rows['one']['sd'], None)
        self.assertIs(rows['one']['sd_first'], None)
        self.assertIs(rows['one']['sd_second'], None)
        self.assertEqual(rows['three']['sd'], 4)
        self.assertIs(rows['three']['sd_first'], None)
        self.assertTrue(math.isclose(rows['three']['sd_second'], 8 ** 0.5, rel_tol=1e-06, abs_tol=1e-12))

    def test_05_family_cannot_publish_shared_results_case1(self):
        families = []
        self.enterContext(mock.patch.object(sys, 'argv', ['aggregate', '--runs', 'unused', '--family', *families, '--write-results']))
        self.enterContext(mock.patch.object(agg, 'check_complete', lambda *a: self.fail('publication guard did not run')))
        with self.assertRaisesRegex(SystemExit, '--family'):
            agg.main()

    def test_05_family_cannot_publish_shared_results_case2(self):
        families = ['noise']
        self.enterContext(mock.patch.object(sys, 'argv', ['aggregate', '--runs', 'unused', '--family', *families, '--write-results']))
        self.enterContext(mock.patch.object(agg, 'check_complete', lambda *a: self.fail('publication guard did not run')))
        with self.assertRaisesRegex(SystemExit, '--family'):
            agg.main()

    def test_06_driver_requires_n_distinct_seeds_case1(self):
        values = [7]
        n = 2
        m = {'families': [{'id': 'x', 'seeds': 'S', 'n': n}]}
        with self.assertRaisesRegex(SystemExit, 'distinct seeds'):
            list(run_seeds.jobs_for(m, {'S': values}, set(), 0))

    def test_06_driver_requires_n_distinct_seeds_case2(self):
        values = [7, 7]
        n = 2
        m = {'families': [{'id': 'x', 'seeds': 'S', 'n': n}]}
        with self.assertRaisesRegex(SystemExit, 'distinct seeds'):
            list(run_seeds.jobs_for(m, {'S': values}, set(), 0))

    def test_06_aggregator_checks_population_before_loading_runs_case1(self):
        values = [7]
        m = {'families': [{'id': 'x', 'kind': 'probe', 'seeds': 'S', 'n': 2}]}
        self.enterContext(mock.patch.object(agg, 'find_runs', lambda *a: self.fail('invalid seed population reached run discovery')))
        with self.assertRaisesRegex(SystemExit, 'distinct seeds'):
            agg.check_complete(m, {'S': values}, [], set())

    def test_06_aggregator_checks_population_before_loading_runs_case2(self):
        values = [7, 7]
        m = {'families': [{'id': 'x', 'kind': 'probe', 'seeds': 'S', 'n': 2}]}
        self.enterContext(mock.patch.object(agg, 'find_runs', lambda *a: self.fail('invalid seed population reached run discovery')))
        with self.assertRaisesRegex(SystemExit, 'distinct seeds'):
            agg.check_complete(m, {'S': values}, [], set())

    def test_07_shield_knees_keep_energy_and_exclusion_reason(self):
        work = make_work()
        e = cli(work, 'shield', '=== background scattered_250keV (mu_W = 1) ===\n -> NO useful thickness in [0,40] mm\n=== background Cs137_662keV (mu_W = 1) ===\n -> useful thickness ~ 12 mm\n=== background Co60_1250keV (mu_W = 1) ===\n -> useful thickness ~ 24 mm\n -> useful thickness: uniform ~NaN mm  vs  directional ~NaN mm\n')
        self.assertEqual(e.get('shield/knee/scattered'), {})
        self.assertEqual(e.get('shield/knee/cs'), {17: 12})
        self.assertEqual(e.get('shield/knee/co'), {17: 24})
        self.assertEqual(e.ledger['shield/knee/scattered']['no_useful_thickness'], 1)
        self.assertEqual(e.ledger['shield/knee/dir']['non_finite'], 1)

    def test_08_all_zero_poisson_response_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'all-zero'):
            cascade_fit.poisson_fit(cascade_fit.np.array([-3.0, -1.0, 2.0]), cascade_fit.np.zeros(3), cascade_fit.np.zeros(3))

    def test_08_iteration_exhaustion_is_refused(self):
        solve = cascade_fit.np.linalg.solve
        updates = iter([0.01, -0.01] * 50)
        self.enterContext(mock.patch.object(cascade_fit.np.linalg, 'solve', lambda a, b: solve(a, b) + cascade_fit.np.array([next(updates), 0])))
        with self.assertRaisesRegex(RuntimeError, 'converge'):
            cascade_fit.poisson_fit(cascade_fit.np.array([-2.0, 0.0, 1.0]), cascade_fit.np.array([2.0, 8.0, 16.0]), cascade_fit.np.zeros(3))

    def test_09_empty_null_configuration_is_not_a_pass(self):

        def row(a, b):
            return {'Repeats': 1000, 'Threshold': 4, 'Trusted': 0, 'TrustedAtCo': 0, 'ExpectedCounts662': a, 'ExpectedCountsRef': b, 'RawThreshold': None}
        nv = csco.nulls({17: {'NullValidation': {'empty': row(0, 0), 'informative': row(0, 9)}}})
        self.assertIs(nv['empty']['PassesOnePercent'], None)
        self.assertIs(nv['empty']['Informative'], False)
        self.assertIs(nv['informative']['PassesOnePercent'], True)
        self.assertEqual(csco.null_pass_counts(nv), (1, 1, 1))

    def test_10_probe_config_hashes_checked_with_line_ending_diagnostic(self):
        work = make_work()
        capture = io.StringIO()
        self.enterContext(contextlib.redirect_stderr(capture))
        (work / 'samples').mkdir()
        (work / 'samples/a.json').write_bytes(b'{\r\n "x": 3\r\n}\r\n')
        fam = {'kind': 'probe', 'id': 'precise'}
        manifest = {'config_sha256': {'a.json': hashlib.sha256(b'{\n "x": 3\n}\n').hexdigest()}}
        self.enterContext(mock.patch.object(run_seeds, 'REPO', work))
        self.assertEqual(run_seeds.changed_configs(manifest, [(fam, 17)]), [])
        self.assertIn('line-ending-only', capture.getvalue())
        (work / 'samples/a.json').write_bytes(b'{"x": 4}')
        self.assertEqual(run_seeds.changed_configs(manifest, [(fam, 17)]), ['a.json'])
