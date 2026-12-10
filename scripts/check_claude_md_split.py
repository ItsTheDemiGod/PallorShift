"""Losslessness check for the CLAUDE.md split (D-102): every non-blank line of CLAUDE.md at tag
claude-md-pre-split must appear in the union of the current CLAUDE.md and the files moved out of it."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
orig = subprocess.run(['git', 'show', 'claude-md-pre-split:CLAUDE.md'], cwd=ROOT, capture_output=True,
                      check=True).stdout.decode('utf-8').replace('\r\n', '\n')
moved = [ROOT / 'docs/DECISION_LEDGER.md', ROOT / 'docs/CHANGELOG.md', ROOT / 'docs/ARCHIVE_superseded_plans.md',
         *sorted((ROOT / 'docs/project_record').glob('*.md'))]
new_claude = set((ROOT / 'CLAUDE.md').read_text(encoding='utf-8').splitlines())
union = set(new_claude)
for p in moved:
    union.update(p.read_text(encoding='utf-8').splitlines())
lines = [l for l in orig.split('\n') if l.strip()]
missing = [l for l in lines if l not in union]
new_only = [l for l in new_claude if l.strip() and l not in set(orig.split('\n'))]
print(f'original non-blank lines {len(lines)}; found {len(lines) - len(missing)}; missing {len(missing)}; '
      f'new summary lines only in CLAUDE.md {len(new_only)}')
for l in missing[:20]:
    print('MISSING:', l[:120])
sys.exit(1 if missing else 0)
