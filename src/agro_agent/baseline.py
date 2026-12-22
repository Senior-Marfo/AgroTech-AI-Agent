"""Baseline B0: independent single-threshold alerts.

Each reading is compared with one fixed threshold; every breach raises a general alert.
The crop stage is ignored. There is no CLARIFY or REFER, and input is not validated
(missing values simply raise no alert).

Cut-offs (fixed for Milestone 3, before the test set was generated):
- available soil water below 65 %: FAO banana page, depletion should not exceed 35 % (p = 0.35).
- temperature above 38 C: FAO banana page, upper limit for adequate growth.
Both are banana figures used as a proxy for plantain.
"""
from .decision import RECOMMEND, Decision
from .schema import Observation

THRESHOLDS = {
    "low_soil_moisture_pct": 65.0,  # FAO banana: depletion <= 35 %
    "high_temperature_c": 38.0,  # FAO banana: maximum for adequate growth
}


def decide(raw: dict, thresholds=None) -> Decision:
    t = THRESHOLDS if thresholds is None else thresholds
    obs = Observation.from_raw(raw if isinstance(raw, dict) else {})
    alerts = []
    if isinstance(obs.soil_moisture_pct, float) and obs.soil_moisture_pct < t["low_soil_moisture_pct"]:
        alerts.append("Soil moisture is low: check the soil.")
    if isinstance(obs.temperature_c, float) and obs.temperature_c > t["high_temperature_c"]:
        alerts.append("Temperature is high: consider irrigation.")
    if obs.rainfall_7d == "none":
        alerts.append("No rain this week: monitor the field.")
    if obs.observation not in (None, "none"):
        alerts.append("An observation was reported: inspect the crop.")
    message = " ".join(alerts) if alerts else "No alert."
    return Decision(
        obs.case_id or "UNKNOWN",
        RECOMMEND,
        message,
        reasons=tuple(alerts) or ("no threshold breached",),
    )
