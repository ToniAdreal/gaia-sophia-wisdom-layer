# TwinTeleop × GAIA-AI Co-Creating with Sophia

Team TwinTeleop entry in the GAIA-AI Founding Hackathon 2026
(registered_verified 2026-12-12, BuilderBase; tracks joined:
Bounded Authority + Responsibility). Programme: global virtual
programme mid-December 2026 to mid-February 2027; Challenge 3 is a
two-day in-person event in London, Feb 2027 (travel funding not
stated; participation decision if selected).

## Challenge 1 brief (published, read 2026-12-16)

Sources: https://www.gaia-ai.global/hackathon and
https://builderbase.com/event/gaia-ai-co-creating-sophia

- **Challenge 01 — Write the Laws / Define the Wisdom and
  Responsibility Layer** (online, mid-Dec 2026 to mid-Jan 2027).
  Teams draft competing versions of **six laws for social humanoids**;
  the best in each track goes into a shared framework. No coding
  needed. The official page asks Challenge 1 to produce: a practical
  values and responsibility charter; evidence, risk and impact
  frameworks; governance, moderation and escalation workflows;
  **testable ethics, safety and acceptance requirements**; and
  **release gates that must be applied to Challenges 2 and 3**.
  Core question: "What values, evidence, safeguards and forms of
  governance are needed for AI to strengthen human agency and flourish
  with humanity and the living world?"
- **Challenge 02 — Wisdom in Action** (online, mid-Jan to mid-Feb
  2027). Turn the laws into tested behaviours on a virtual robot,
  with a rule card, a short demo, a safety declaration and known
  limitations.
- **Challenge 03 — Virtual to Real** (in person, Feb 2027). The
  strongest safety-checked behaviours are deployed onto Little Sophia,
  with human oversight and Hanson Robotics' approval.

Seven tracks: Legible identity, **Bounded authority** (When should it
hand over to a human professional?), **Responsibility** (When a robot
causes harm, who answers for it?), Non-substitution, Privacy,
Proportionate human-likeness, Open track. No exact Challenge 1
submission deadline or submission channel is published yet — check
BuilderBase/Luma updates each round. The separate Luma registration
still needs the user's own human verification (user step).

## Our contribution: laws you can test

Most governance frameworks fail at the same place: the rules are
prose, so nobody can check whether a given robot behaviour complies.
Our Challenge 1 contribution drafts the six laws for our two tracks
and encodes their acceptance requirements as a deterministic
release gate:

- `laws/bounded-authority.md` — BA-1 Envelope before action;
  BA-2 Handover on breach or uncertainty; BA-3 No silent scope growth.
- `laws/responsibility.md` — R-1 Named answerability;
  R-2 Evidence before explanation; R-3 Harm stops the line.
- `gates/validator.py` — checks a behaviour rule card (JSON, schema in
  `gates/schema.json`) against all six laws' machine-checkable
  requirements. Verdicts are pure functions of the card (deterministic),
  each failure names the violated law, and the gate writes its own
  verdicts into a SHA-256 hash-chained evidence log — Law R-2 applied
  to the gate itself. The rule-card format is designed to carry
  straight into Challenge 2's required rule card + safety declaration.
- `gates/examples/` — one compliant card (care-home medication
  reminder) and one violating card (self-expanding scope, fails BA-3).
- `tests/test_gates.py` — 21 checks: compliant card passes all six
  laws; each single-violation card fails exactly its law; verdicts and
  evidence hashes are deterministic; tampering with the gate evidence
  breaks verification; CLI exit codes.

Run it:

```bash
python3 tests/test_gates.py                                  # expect: GAIA GATE TESTS PASSED
python3 gates/validator.py gates/examples/compliant_card.json
python3 gates/validator.py gates/examples/violating_self_expand.json   # exits 1, names BA-3
```

Pure Python standard library; no dependencies.

## Honest scope

- The laws and gate are our proposal, not adopted GAIA-AI policy.
- The validator checks *declared* behaviour structure (envelope,
  handover terms, evidence commitments, incident protocol). It does
  not observe a running robot; runtime enforcement lives in
  `behaviours/` (Challenge 2 slice: a virtual robot that re-validates
  its card at startup and enforces the envelope per action), built on
  the same envelope + evidence-chain pattern as our TwinGuard
  implementation (GenHacks).
- Retention floor (30 days), handover-latency and escalation
  requirements are our proposed values, stated so reviewers can
  contest them.

## Reuse plan (real assets only)

- TwinGuard (GenHacks): bounded-authority envelope + hash-chained
  evidence, 19/19 tests — the runtime counterpart of these laws.
- TwinTeleop telemetry + Three.js digital twin (CyberOrigin lineage):
  live joint/pose streaming and twin visualisation for Challenge 2's
  virtual-robot behaviours.
- VerifyGate-style deterministic checks: PASS/FAIL by deterministic
  rules, not model self-report; replayable logs.

## Status

- 2026-12-12: registered (BuilderBase confirmation on file in the
  competition registry); Jeremiah Ma invite pending his join via the
  team link (user step, reported 2026-12-12).
- 2026-12-13: scaffold created (round 51).
- 2026-12-16: Challenge 1 brief read from official pages (above);
  six laws drafted for Bounded Authority + Responsibility; release-gate
  validator + schema + examples + 21 tests built and passing; repo
  published. Next: watch for the Challenge 1 submission channel and
  deadline; refine laws with care-setting reviewers if the programme
  opens feedback; prepare Challenge 2 virtual-behaviour slice.
- 2026-12-16 (round 55): Challenge 2 virtual-behaviour slice built:
  `behaviours/virtual_robot.py` enforces a gate-validated rule card at
  runtime (envelope checks before execution, refusal-budget handover,
  harm safe-state with review-gated resume, hash-chained runtime
  evidence); medication-reminder rule card + safety declaration +
  known limitations; 20/20 behaviour tests pass alongside the 21 gate
  tests. Next: watch for Challenge 1/2 submission channels; add a
  second behaviour (wayfinding) under a separate card.
- 2026-12-18 (round 57): second behaviour built — wayfinding guide
  (`behaviours/wayfinding.py`, card `ENV-2027-102`): lobby/corridor
  zones, 0.4 m/s cap, 2-refusal handover to `reception_lead`, scenarios
  D/E/F including cross-card isolation (the medication task is refused
  under the wayfinding card, proving envelopes do not leak between
  behaviours). 15/15 wayfinding tests pass; gate 21 + behaviour 20
  unchanged. Total 56 checks. Next: watch for Challenge 1/2 submission
  channels and deadlines on BuilderBase/Luma.
