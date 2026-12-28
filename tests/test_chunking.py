from pathlib import Path

import pytest

from src.tools.chunking import PolicyChunk, load_all_chunks, split_policy

POLICY_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"


@pytest.fixture(scope="module")
def all_chunks() -> list[PolicyChunk]:
    return load_all_chunks(POLICY_DIR)


def test_all_policies_give_24_chunks(all_chunks):
    assert len(all_chunks) == 24


def test_every_policy_has_both_languages(all_chunks):
    counts: dict[tuple[str, str], int] = {}
    for chunk in all_chunks:
        key = (chunk.policy_type, chunk.language)
        counts[key] = counts.get(key, 0) + 1

    for policy_type in {chunk.policy_type for chunk in all_chunks}:
        en = counts.get((policy_type, "en"), 0)
        ar = counts.get((policy_type, "ar"), 0)
        assert en == 4, f"{policy_type}: expected 4 en chunks, got {en}"
        assert ar == 4, f"{policy_type}: expected 4 ar chunks, got {ar}"


def test_content_has_title_section_and_text():
    first = split_policy(POLICY_DIR / "refunds.en.md")[0]

    title_line = first.content.splitlines()[0]
    assert title_line == "# Refunds and returns"
    assert first.section in first.content
    assert "14 days" in first.content