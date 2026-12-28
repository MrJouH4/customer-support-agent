from pathlib import Path

from pydantic import BaseModel, Field


class PolicyChunk(BaseModel):
    """A single chunk of a policy document, ready for embedding or retrieval."""

    source: str = Field(
        ...,
        description="Source filename, e.g. 'refunds.en.md'",
        examples=["refunds.en.md"],
    )
    policy_type: str = Field(
        ...,
        description="Policy category, e.g. 'refunds', 'shipping'",
        examples=["refunds"],
    )
    language: str = Field(
        ...,
        description="ISO 639-1 language code, e.g. 'en'",
        examples=["en"],
    )
    section: str = Field(
        ...,
        description="Section heading, e.g. 'Return window'",
        examples=["Return window"],
    )
    content: str = Field(
        ...,
        description="The chunk text: title, section name, and section body",
        examples=[
            ("# Refunds Policy\n\n## Return window\n\n"
            "You may return most items within 14 days of delivery.")
        ],
    )


def split_policy(path: Path) -> list[PolicyChunk]:
    """Split a markdown policy file into one PolicyChunk per section."""
    text = path.read_text(encoding="utf-8")

    # "refunds.en.md" -> stem "refunds.en" -> ("refunds", "en")
    policy_type, language = path.stem.split(".")

    # First part is the title, the rest are the sections.
    parts = text.split("\n## ")
    title = parts[0].strip()
    raw_sections = parts[1:]

    chunks: list[PolicyChunk] = []
    for raw in raw_sections:
        # First line is the section name, the rest is the body.
        section_name, _, section_text = raw.partition("\n")
        section_name = section_name.strip()
        section_text = section_text.strip()

        chunks.append(
            PolicyChunk(
                source=path.name,
                policy_type=policy_type,
                language=language,
                section=section_name,
                content=f"{title}\n\n## {section_name}\n\n{section_text}",
            )
        )

    return chunks

def load_all_chunks(policy_dir: Path) -> list[PolicyChunk]:
    """Load and split every markdown policy in a directory into one flat list."""
    chunks: list[PolicyChunk] = []
    for path in sorted(policy_dir.glob("*.md")):
        chunks.extend(split_policy(path))
    return chunks