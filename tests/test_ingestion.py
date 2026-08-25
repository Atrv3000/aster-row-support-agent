from app.ingestion import ingest_knowledge_base


def test_knowledge_base_loads():
    chunks = ingest_knowledge_base()

    assert len(chunks) > 0

    filenames = {chunk.filename for chunk in chunks}

    assert "01-returns-policy-current.md" in filenames
    assert "02-returns-policy-legacy.md" in filenames
    assert "14-internal-content-migration-notes.md" in filenames


def test_chunks_preserve_metadata():
    chunks = ingest_knowledge_base()

    current_policy = [
        chunk
        for chunk in chunks
        if chunk.filename == "01-returns-policy-current.md"
    ]

    assert current_policy

    for chunk in current_policy:
        assert chunk.metadata


def test_chunks_have_sources():
    chunks = ingest_knowledge_base()

    for chunk in chunks:
        assert chunk.filename
        assert chunk.heading
        assert chunk.text
        assert chunk.source