from pathlib import Path

import frontmatter

from .models import DocumentChunk


KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge-base"


def load_documents() -> list[tuple[str, dict, str]]:
    """
    Load all Markdown documents from the knowledge base.

    Returns:
        A list of:
        (filename, metadata, markdown_content)
    """
    documents = []

    for path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):
        post = frontmatter.load(path)

        documents.append(
            (
                path.name,
                dict(post.metadata),
                post.content,
            )
        )

    return documents


def split_into_chunks(
    filename: str,
    metadata: dict,
    content: str,
) -> list[DocumentChunk]:
    """
    Split a Markdown document into chunks while preserving headings.

    Each ## heading starts a new chunk.
    """
    lines = content.splitlines()

    chunks: list[DocumentChunk] = []

    current_heading = "General"
    current_lines: list[str] = []

    def flush_chunk() -> None:
        text = "\n".join(current_lines).strip()

        if not text:
            return

        chunks.append(
            DocumentChunk(
                text=text,
                filename=filename,
                heading=current_heading,
                metadata=metadata.copy(),
            )
        )

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("## "):
            flush_chunk()

            current_heading = stripped[3:].strip()
            current_lines = []
            continue

        # Ignore top-level document title because the heading
        # hierarchy is more useful at the section level.
        if stripped.startswith("# "):
            continue

        current_lines.append(line)

    flush_chunk()

    return chunks


def ingest_knowledge_base() -> list[DocumentChunk]:
    """
    Load every knowledge-base document and split it into chunks.
    """
    all_chunks: list[DocumentChunk] = []

    for filename, metadata, content in load_documents():
        chunks = split_into_chunks(
            filename=filename,
            metadata=metadata,
            content=content,
        )

        all_chunks.extend(chunks)

    return all_chunks