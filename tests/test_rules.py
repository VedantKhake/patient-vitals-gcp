from src.rules import classify_alert


def base():
    return {
        "heart_rate": 75, "systolic_bp": 120, "diastolic_bp": 80,
        "oxygen_saturation": 98.0, "temperature_c": 36.8, "respiratory_rate": 16,
    }


def test_normal():
    level, reasons = classify_alert(base())
    assert level == "NORMAL"
    assert reasons == []


def test_warning():
    row = base(); row["oxygen_saturation"] = 92.0
    level, reasons = classify_alert(row)
    assert level == "WARNING"
    assert "low_oxygen_saturation" in reasons


def test_critical():
    row = base(); row["oxygen_saturation"] = 87.0
    level, reasons = classify_alert(row)
    assert level == "CRITICAL"
    assert "critical_oxygen_saturation" in reasons
