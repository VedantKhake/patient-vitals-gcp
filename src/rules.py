from __future__ import annotations


def classify_alert(v: dict) -> tuple[str, list[str]]:
    """Return alert severity and reasons using demo thresholds (not medical advice)."""
    reasons: list[str] = []
    critical = False
    warning = False

    hr = int(v["heart_rate"])
    sys = int(v["systolic_bp"])
    dia = int(v["diastolic_bp"])
    spo2 = float(v["oxygen_saturation"])
    temp = float(v["temperature_c"])
    rr = int(v["respiratory_rate"])

    if hr < 45 or hr > 140:
        critical = True; reasons.append("critical_heart_rate")
    elif hr < 55 or hr > 110:
        warning = True; reasons.append("abnormal_heart_rate")

    if sys < 85 or sys > 190 or dia > 120:
        critical = True; reasons.append("critical_blood_pressure")
    elif sys < 95 or sys > 160 or dia > 100:
        warning = True; reasons.append("abnormal_blood_pressure")

    if spo2 < 90:
        critical = True; reasons.append("critical_oxygen_saturation")
    elif spo2 < 94:
        warning = True; reasons.append("low_oxygen_saturation")

    if temp >= 40.0 or temp < 35.0:
        critical = True; reasons.append("critical_temperature")
    elif temp >= 38.0:
        warning = True; reasons.append("fever")

    if rr < 9 or rr > 30:
        critical = True; reasons.append("critical_respiratory_rate")
    elif rr < 12 or rr > 24:
        warning = True; reasons.append("abnormal_respiratory_rate")

    return ("CRITICAL" if critical else "WARNING" if warning else "NORMAL", reasons)
