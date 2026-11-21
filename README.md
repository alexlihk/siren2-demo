# SIREN 2.0 — Field-Level Manipulation Detection (Demo)

Research code and anonymized aggregate metrics from a real-case deployment by the
**Greater Bay Area AI Safety & Development Standing Committee (3token.org)**. Companion to the paper draft *Actorless Cascades:
Detecting Narrative Manipulation in Public Opinion Fields Without Attributable Sources*.

## What SIREN 2.0 does
It detects manipulation as a **field property** (no attributable actor needed), via four indicators:
- **M1** frame-baseline deviation (coder-free TF-IDF path included — no manual coding, no kappa)
- **M2** claim-bundling inhomogeneity
- **M3** attribution-jump rate
- **M4** field-morphology vector (+ sub-indicators M1c, granularity loss)

It also **quantifies its own detection limit** (MDE power analysis) — a deadzone result
is reported as *no information*, never as a pass.

## Contents
- `scripts/` — four standalone Python scripts (stdlib only, `python -I` recommended)
  - `siren_supplementary_run.py` — M1/M3/M4 field metrics + deadzone MDE
  - `m1_nocodebook_run.py` — coder-free M1 (char-bigram TF-IDF vs baseline/attack clusters)
  - `m4_editor_baseline.py` — wiki editor occupancy-vs-pulse baseline
  - `siren20_alert_demo.py` — assembles metrics into a (PROVISIONAL) alert report
- `data/` — anonymized aggregate metrics only. Raw case corpus is withheld
  (privacy + ongoing legal proceedings); metrics are reproduced in the paper.

## Data policy
Case anonymized as HK-STEM-COMP-2025; no personal data, no verbatim comments,
no personally identifying details in this repository. Thresholds are PROVISIONAL
until held-out calibration (see paper §5). "Absence of discovery != absence of occurrence."

## License / contact
MIT. Methodology discussion welcome — Greater Bay Area AI Safety & Development Standing Committee (3token.org).
