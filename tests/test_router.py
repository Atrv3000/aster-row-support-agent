from app.router import looks_like_order_question


def test_order_questions():
    assert looks_like_order_question("Where is my order?")
    assert looks_like_order_question("Can I track my package?")
    assert looks_like_order_question("When will my shipment arrive?")


def test_non_order_questions():
    assert not looks_like_order_question(
        "What is your return policy?"
    )
    assert not looks_like_order_question(
        "Can I return something I bought on sale?"
    )

def test_order_id_is_order_question():
    assert looks_like_order_question("Where is ORD-1003?")
    assert looks_like_order_question("Check ORD-9999")