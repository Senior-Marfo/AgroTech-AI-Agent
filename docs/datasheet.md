# Test-case datasheet: AgroTech synthetic plantain scenarios (version 1.0, 22 Dec 2026)

**Purpose.** Compare advisory decision policies (B0, P1, ablations) on identical cases. Not for training
and not evidence about real farms.

**Composition.** 90 simulated reports: 30 development (10 per category) and 60 frozen test (20 per category).
Fields: case_id, crop, stage, soil_moisture_pct (% of available soil water), temperature_c, rainfall_7d,
observation. `category` and `subtype` are analysis tags and are never passed to a system.

| Test category | Subtypes (count) |
| --- | --- |
| normal (20) | 4 per stage; includes 2 dry-and-depleted and 2 dry-but-moist water cases |
| ambiguous (20) | missing field (8), unexplained sign (5), wrong-stage observation (5), socket import (2) |
| failure (20) | other crop (7), unknown stage (5), impossible value (5), invalid entry (3) |

**Creation.** `evaluation/generate_scenarios.py`, seed 313. Stratified by category, subtype and (normal cases)
stage. Soil water 10-100 %, temperature 22-42 C, rainfall and observation drawn from fixed lists.

**Labels.** Provisional: `docs/labelling_guide.md` applied by script. Not yet independently labelled by two
members. Held outside the public repository; SHA-256 in `evaluation/FROZEN.sha256`.

**Not covered.** Several observations at once, sensor error, local-language input, seasons, regions,
cultivars, real farmer reports.

**Representativeness.** Not representative: uniform sampling and a deliberately high share (two thirds)
of ambiguous and failure cases.

**Permissions.** Team-generated; no personal data; no human participants.

**Changes after freezing.** None. Log any change here with date and reason.
