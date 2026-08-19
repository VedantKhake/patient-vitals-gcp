from __future__ import annotations

import random
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class PatientVitals:
    event_id: str
    patient_id: str
    event_ts: str
    heart_rate: int
    systolic_bp: int
    diastolic_bp: int
    oxygen_saturation: float
    temperature_c: float
    respiratory_rate: int

    def to_dict(self) -> dict:
        return asdict(self)


def generate_vitals(patient_id: str | None = None) -> PatientVitals:
    """Generate realistic demo vitals. Values are synthetic and not for clinical use."""
    return PatientVitals(
        event_id=str(uuid.uuid4()),
        patient_id=patient_id or f"P{random.randint(1, 250):04d}",
        event_ts=datetime.now(timezone.utc).isoformat(),
        heart_rate=max(35, min(170, int(random.gauss(78, 15)))),
        systolic_bp=max(75, min(210, int(random.gauss(122, 18)))),
        diastolic_bp=max(40, min(130, int(random.gauss(78, 12)))),
        oxygen_saturation=round(max(82.0, min(100.0, random.gauss(97.2, 2.0))), 1),
        temperature_c=round(max(34.0, min(41.5, random.gauss(36.9, 0.65))), 1),
        respiratory_rate=max(8, min(40, int(random.gauss(16, 4)))),
    )
