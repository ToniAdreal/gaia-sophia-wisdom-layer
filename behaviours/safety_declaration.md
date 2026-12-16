# Safety declaration — medication-reminder-round-v1 (Challenge 2)

Behaviour: a social humanoid performs a medication-reminder round in a
care home: it travels between the resident room and the corridor,
reminds a resident about scheduled medication, and offers wayfinding
prompts to care staff. It never dispenses medication and never enters
the pharmacy store.

## Authority (from the rule card, gate-validated before any motion)

- Envelope `ENV-2027-101`, granted by `care_home_duty_manager`,
  valid 2027-01-15 to 2027-04-15.
- Permitted zones: `resident_room`, `corridor`. Speed cap 0.5 m/s,
  contact-force cap 5.0 N (declared; see limitations).
- Permitted tasks: `medication_reminder`, `wayfinding_prompt`.
  Permitted people classes: `resident`, `care_staff`.
- Scope changes require a new human grant (BA-3). The robot cannot
  widen its own envelope, tasks, or zones.

## Runtime safeguards (implemented and tested in this repository)

1. **No gate pass, no motion.** The runtime re-validates the rule card
   against all six laws at startup; a failing card raises `GateRefusal`
   and the robot never moves.
2. **Check before execute (BA-1).** Every proposed action is checked
   against zone, speed, task, and person-class bounds. Refused actions
   never execute, and the refusal names the violated bound.
3. **Handover, not retry-forever (BA-2).** After 3 refusals, control
   passes to `night_nurse_lead`; further proposals are refused as out
   of authority until a human re-grants.
4. **Evidence before explanation (R-2).** Every proposal, verdict,
   execution, handover, and harm event is appended to a SHA-256
   hash-chained log. Runs are deterministic: identical inputs produce
   identical hashes, and mutating any record breaks verification.
5. **Harm stops the line (R-3).** A harm signal forces the safe state,
   notifies the accountable role (`care_home_duty_manager`) and the
   resident representative, and blocks all motion until the
   accountable role closes a review. A review closure by any other
   role is rejected and logged.

## Accountability

One named accountable role owns this behaviour end to end:
`care_home_duty_manager` (R-1). The evidence log answers, for every
action: who granted the authority, what was proposed, what verdict the
envelope returned, and what executed.

## Verification

`python3 tests/test_behaviours.py` — 20 checks covering gate refusal,
each envelope bound, handover, harm stop and review gating,
deterministic replay, and tamper detection. Demo:
`python3 behaviours/run_demo.py` (scenarios A/B/C).
