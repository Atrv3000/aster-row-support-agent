from app.retrieval import Retriever


def test_retriever_returns_results():
    retriever = Retriever()

    results = retriever.search(
        "How long do I have to return an unused backpack?"
    )

    assert results


def test_legacy_policy_is_excluded():
    retriever = Retriever()

    results = retriever.search(
        "How long do I have to return an unused backpack?"
    )

    filenames = [r.chunk.filename for r in results]

    assert "02-returns-policy-legacy.md" not in filenames
    assert "14-internal-content-migration-notes.md" not in filenames


def test_breeze_sources_are_retrieved():
    retriever = Retriever()

    results = retriever.search(
        "Can I put the Breeze Tumbler in the dishwasher?"
    )

    filenames = [r.chunk.filename for r in results]

    assert "11-product-care.md" in filenames
    assert "12-breeze-tumbler-product-card.md" in filenames