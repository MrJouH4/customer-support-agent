from src.tools.chunking import PolicyChunk
from src.tools.policy_store import merge_rrf


def make_chunk(section: str) -> PolicyChunk:
    return PolicyChunk(
        source="refunds.en.md", policy_type="refunds", language="en", section=section, content=section
    )


def test_merge_rrf_puts_chunks_from_both_lists_first():
    a, b, c = make_chunk("A"), make_chunk("B"), make_chunk("C")

    result = merge_rrf([[a, b, c], [c, a]])

    assert [chunk.section for chunk in result] == ["A", "C", "B"]