# Safety declaration — wayfinding-guide-v1 (Challenge 2, second behaviour)

Behaviour: a social humanoid in a care-home lobby guides residents and
visitors toward rooms and gives directions prompts. It never leads
anyone through the garden door and never performs care tasks.

## Authority (from the rule card, gate-validated before any motion)

- Envelope `ENV-2027-102`, granted by `care_home_duty_manager`,
  valid 2027-01-15 to 2027-04-15.
- Permitted zones: `lobby`, `corridor`. Speed cap 0.4 m/s,
  contact-force cap 5.0 N (declared; see limitations in
  `known_limitations.md`, which apply unchanged).
- Permitted tasks: `guide_to_room`, `directions_prompt`.
  Permitted people classes: `resident`, `visitor`.
- Handover: after 2 refusals, control passes to `reception_lead`
  (20 s declared latency bound). Scope changes require a new human
  grant (BA-3).

## Why a second behaviour

The medication-reminder slice proved the runtime enforces one card.
This behaviour proves the runtime is card-driven: zones, tasks, people
classes, the tighter 0.4 m/s cap, and the 2-refusal budget all come
from `rule_cards/wayfinding_guide.json`, and the runtime refuses the
medication behaviour's task under this card (cross-card isolation,
scenario F). Envelopes do not leak between behaviours.

## Runtime safeguards (same mechanisms as the medication slice)

1. No gate pass, no motion (six-law re-validation at startup).
2. Check before execute (BA-1): zone, speed, task, person class.
3. Handover at the card's refusal budget (BA-2): 2 here, 3 on the
   medication card — the budget is data, not code.
4. SHA-256 hash-chained evidence for every decision (R-2);
   deterministic replay, tamper-evident.
5. Harm forces the safe state; only `care_home_duty_manager` review
   closure resumes motion (R-3).

## Verification

`python3 tests/test_wayfinding.py` — 15 checks: gate pass, card-driven
speed cap, visitor class, garden-door refusal, 2-refusal handover,
cross-card isolation, deterministic replay, distinct envelope ids.
Demo: `python3 behaviours/wayfinding.py` (scenarios D/E/F).
