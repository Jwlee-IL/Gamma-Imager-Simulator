"""Known-answer tests for samples/testing/doc_counts.py (document counts checked against their source)."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'testing'))
import doc_counts  # noqa: E402

SRS = """| ID | Requirement |
|---|---|
| SR-NAV-01 | one |
| SR-NAV-02 | *Withdrawn* — replaced |
| SR-RUN-01 | two |
| SR-RUN-02 | three |
| SR-RUN-02 | three |
"""

WORKSPACES = {
    'A.cs': 'public sealed partial class AlphaWorkspaceViewModel : WorkspaceViewModel\n{\n}\n',
    'B.cs': 'public sealed partial class BetaWorkspaceViewModel(MainViewModel shared, IFoo foo)\n'
            '    : WorkspaceViewModel("Beta", "Workspace.Beta")\n{\n}\n',
    'B.Part.cs': 'public sealed partial class BetaWorkspaceViewModel\n{\n}\n',
    'Base.cs': 'public abstract partial class WorkspaceViewModel(string t, string a) : ObservableObject\n{\n}\n',
    'Other.cs': 'public sealed partial class OptionsViewModel : ObservableObject\n{\n}\n',
}


class DocCountsTests(unittest.TestCase):
    def test_srs_counts_active_withdrawn_groups(self):
        # 4 distinct IDs (one repeated identically), 1 withdrawn, 2 groups — unequal on purpose.
        self.assertEqual(doc_counts.srs_counts(SRS),
                         {'srs_ids': 4, 'srs_withdrawn': 1, 'srs_active': 3, 'srs_groups': 2})

    def test_srs_conflicting_duplicate_is_refused(self):
        with self.assertRaises(ValueError):
            doc_counts.srs_counts(SRS + '| SR-RUN-01 | changed |\n')

    def test_workspace_count_takes_only_concrete_workspaces(self):
        with tempfile.TemporaryDirectory() as d:
            for name, text in WORKSPACES.items():
                (pathlib.Path(d) / name).write_text(text, encoding='utf-8')
            self.assertEqual(doc_counts.workspace_count(pathlib.Path(d)), 2)

    def test_check_flags_a_wrong_number_a_word_number_and_a_missing_statement(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / 'docs').mkdir()
            (root / 'src/Gcam.Studio.Core/ViewModels').mkdir(parents=True)
            (root / 'docs/VV.Studio.SRS.md').write_text(SRS, encoding='utf-8')
            for name, text in WORKSPACES.items():
                (root / 'src/Gcam.Studio.Core/ViewModels' / name).write_text(text, encoding='utf-8')
            (root / 'docs/Doc.md').write_text('We have three active rows and five workspaces.\n', encoding='utf-8')
            statements = [('docs/Doc.md', r'have (?P<n>\w+) active rows', 'srs_active'),
                          ('docs/Doc.md', r'and (?P<n>\w+) workspaces', 'workspaces'),
                          ('docs/Doc.md', r'(?P<n>\w+) groups', 'srs_groups')]
            counts, problems = doc_counts.check(root, statements)
            self.assertEqual(counts['srs_active'], 3)
            self.assertEqual(len(problems), 2, problems)
            self.assertIn('quotes five for workspaces, source gives 2', problems[0])
            self.assertIn('statement not found', problems[1])

    def test_repository_documents_match_their_sources(self):
        counts, problems = doc_counts.check()
        self.assertEqual(problems, [])
        self.assertGreater(counts['srs_active'], 0)


if __name__ == '__main__':
    unittest.main()
