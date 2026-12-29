from app.airline_tools import lookup_booking, flight_status, policy_lookup


def test_demo_booking_lookup():
    result = lookup_booking("AB123456")
    assert result["flight"] == "FL100"


def test_unknown_booking_is_not_found():
    assert lookup_booking("NOPE")["found"] is False


def test_flight_status():
    assert flight_status("FL205")["status"] == "Delayed 25 minutes"


def test_policy_lookup():
    assert "carry-on" in policy_lookup("baggage")["policy"]
