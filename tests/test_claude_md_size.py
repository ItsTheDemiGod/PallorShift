"""CLAUDE.md must stay a compact working memory (D-102): at most 40,000 characters."""
from pathlib import Path


def test_claude_md_size():
    text = (Path(__file__).resolve().parents[1] / 'CLAUDE.md').read_text(encoding='utf-8')
    assert len(text) <= 40_000, f'CLAUDE.md has {len(text)} characters; move detail into docs/'
