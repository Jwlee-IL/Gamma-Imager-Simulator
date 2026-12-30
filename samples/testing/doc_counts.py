"""Count what the documents quote and check every quoted count against the source.

The counts that drift (software requirement IDs, withdrawn rows, requirement groups, Studio workspaces) are computed
from their single source of truth — the SRS requirement tables and the Studio view-model classes — and every
statement listed in STATEMENTS must quote exactly that number. A statement that no longer matches its pattern is an
error too, so a reworded sentence cannot silently escape the check.

    python -B samples/testing/doc_counts.py            # print the computed counts
    python -B samples/testing/doc_counts.py --check    # exit 1 on any mismatch (CI)
"""
import argparse
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]

WORDS = {w: i for i, w in enumerate(
    'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
    'seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five'.split())}

# (document, pattern with one group <n>, computed key). Every pattern must match at least once.
STATEMENTS = [
    ('docs/VV.Gcam.Overview.md', r'The engineering viewer has (?P<n>\w+) active software requirement IDs', 'srs_active'),
    ('docs/VV.Gcam.Overview.md', r'active software requirement IDs \((?P<n>[\w-]+) withdrawn\)', 'srs_withdrawn'),
    ('docs/VV.Gcam.Overview.md', r'\(\w+ withdrawn\), (?P<n>[\w-]+) workspaces', 'workspaces'),
    ('docs/VV.Gcam.Overview.md', r'Studio SRS<br/>(?P<n>\w+) active software requirements', 'srs_active'),
    ('docs/VV.Studio.md', r'^- (?P<n>\w+) active software requirement IDs', 'srs_active'),
    ('docs/VV.Studio.md', r'active software requirement IDs plus (?P<n>[\w-]+) withdrawn IDs', 'srs_withdrawn'),
    ('docs/VV.Studio.md', r'\*\*(?P<n>\w+) active\*\* in [\w-]+ groups', 'srs_active'),
    ('docs/VV.Studio.md', r'\*\*\w+ active\*\* in (?P<n>[\w-]+) groups', 'srs_groups'),
    ('docs/VV.Studio.md', r'(?P<n>[\w-]+) withdrawn rows \(', 'srs_withdrawn'),
    ('docs/VV.Studio.SRS.md', r'^- (?P<n>\w+) active requirements \(plus', 'srs_active'),
    ('docs/VV.Studio.SRS.md', r'active requirements \(plus (?P<n>[\w-]+) withdrawn rows\)', 'srs_withdrawn'),
    ('docs/VV.Studio.SRS.md', r'withdrawn rows\) in (?P<n>[\w-]+) groups', 'srs_groups'),
]


def number(token):
    token = token.lower()
    if token.isdigit():
        return int(token)
    if token in WORDS:
        return WORDS[token]
    raise ValueError(f'not a count: {token!r}')


def srs_counts(text):
    """Active, withdrawn and group counts from the SRS requirement tables (one row per ID; a withdrawn row starts
    with *Withdrawn*)."""
    rows = {}
    for rid, rest in re.findall(r'^\| (SR-[A-Z0-9]+-\d+)\s*\|(.*)$', text, re.M):
        if rid in rows and rows[rid] != rest:
            raise ValueError(f'{rid} appears twice with different text')
        rows[rid] = rest
    withdrawn = sum(1 for rest in rows.values() if rest.strip().startswith('*Withdrawn*'))
    groups = {rid.rsplit('-', 1)[0] for rid in rows}
    return {'srs_ids': len(rows), 'srs_withdrawn': withdrawn, 'srs_active': len(rows) - withdrawn,
            'srs_groups': len(groups)}


def workspace_count(view_models):
    """Concrete Studio workspaces: sealed classes deriving from WorkspaceViewModel (one per workspace)."""
    names = set()
    for path in view_models.glob('*.cs'):
        names.update(re.findall(r'public sealed partial class (\w+)\b[^{;]*?:\s*WorkspaceViewModel\b',
                                path.read_text(encoding='utf-8'), re.S))
    return len(names)


def compute(repo=REPO):
    counts = srs_counts((repo / 'docs/VV.Studio.SRS.md').read_text(encoding='utf-8'))
    counts['workspaces'] = workspace_count(repo / 'src/Gcam.Studio.Core/ViewModels')
    return counts


def check(repo=REPO, statements=STATEMENTS):
    counts = compute(repo)
    problems = []
    for doc, pattern, key in statements:
        text = (repo / doc).read_text(encoding='utf-8')
        found = [m['n'] for m in re.finditer(pattern, text, re.M)]
        if not found:
            problems.append(f'{doc}: statement not found ({pattern})')
        for token in found:
            if number(token) != counts[key]:
                problems.append(f'{doc}: quotes {token} for {key}, source gives {counts[key]}')
    return counts, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    counts, problems = check()
    print(' '.join(f'{k}={v}' for k, v in sorted(counts.items())))
    for p in problems:
        print('MISMATCH: ' + p, file=sys.stderr)
    if args.check and problems:
        return 1
    if args.check:
        print(f'document counts: {len(STATEMENTS)} statements match')
    return 0


if __name__ == '__main__':
    sys.exit(main())
