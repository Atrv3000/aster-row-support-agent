from app.orders import lookup_order


def test_valid_order():
    result = lookup_order("ORD-1003")

    assert result["found"] is True
    assert result["status"] == "shipped"


def test_case_and_whitespace_normalization():
    result = lookup_order(" ord-1003 ")

    assert result["found"] is True
    assert result["order_id"] == "ORD-1003"


def test_unknown_order():
    result = lookup_order("ORD-9999")

    assert result["found"] is False


def test_cancelled_order_hides_stale_delivery_data():
    result = lookup_order("ORD-1004")

    assert result["found"] is True
    assert result["status"] == "cancelled"
    assert result["estimated_delivery"] is None
    assert result["carrier"] is None
    assert result["tracking_number"] is None


def test_missing_delivery_estimate():
    result = lookup_order("ORD-1011")

    assert result["found"] is True
    assert result["estimated_delivery"] is None


def test_internal_data_is_not_exposed():
    result = lookup_order("ORD-1005")

    assert "internal" not in result
    assert "risk_score" not in result
    assert "warehouse_note" not in result
    assert "email" not in result
    assert "shipping_address" not in result