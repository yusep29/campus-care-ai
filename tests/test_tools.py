from agent.tools import check_student, check_payment, check_schedule

def test_known_student():
    assert check_student("20260001")["name"] == "Andi Pratama"

def test_payment_for_demo_student():
    result = check_payment("20260001")
    assert result["found"] is True
    assert result["payments"][0]["status"] == "PAID"

def test_schedule_filter():
    result = check_schedule("20260001", "Data Mining")
    assert result["found"] is True
    assert result["schedules"][0]["subject"] == "Data Mining"

def test_unknown_student():
    assert check_student("99999999").get("found") is False
