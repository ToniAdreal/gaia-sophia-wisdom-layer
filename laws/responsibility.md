# Laws for Social Humanoids — Responsibility track

Team TwinTeleop contribution to GAIA-AI Challenge 1 "Write the Laws"
(Founding Hackathon 2026). Track question: *When a robot causes harm,
who answers for it?*

These three laws are written to be testable. Each law states the rule,
why it exists in a care setting, the acceptance requirement a reviewer
can check, and the evidence that must exist for the check to pass. The
machine-checkable subset is encoded in `../gates/` and enforced by the
validator there.

## Law R-1 — Named answerability

**Statement.** Every autonomous action of a social humanoid has
exactly one named accountable human role. "The system", "the model",
and "the vendor" are not accountable roles. The role must be a person
or office that can receive a complaint, order a stop, and answer for
the outcome.

**Rationale.** Responsibility that belongs to everyone belongs to no
one. A resident harmed by a robot's action needs a named human who
must respond, not a support ticket queue.

**Testable acceptance requirement.**
- Every behaviour declaration names an accountable role drawn from the
  deployment's declared role registry; a missing or unregistered role
  fails.
- Every action record carries the accountable role in force at the
  time of the action.

**Evidence required.** The role registry for the deployment plus
per-action accountable-role fields in the evidence log.

## Law R-2 — Evidence before explanation

**Statement.** After any incident, and on request by an affected
person or their representative, the operator must produce a
tamper-evident, replayable record of what was decided, under what
authority, and with what sensor evidence — before any narrative
explanation is accepted. An explanation that cannot be checked
against the record does not discharge responsibility.

**Rationale.** Post-hoc stories are cheap and self-serving. A
hash-chained, replayable record lets an independent reviewer re-judge
each decision against the authority in force at the time and confirm
or refute the operator's account.

**Testable acceptance requirement.**
- The behaviour declaration commits to a hash-chained evidence log
  that supports deterministic replay, with a declared retention period
  of at least 30 days.
- The evidence chain verifies end to end; mutating any record breaks
  verification.
- Replay re-judges recorded decisions against the recorded authority
  and reproduces the recorded verdicts.

**Evidence required.** The evidence log itself, its verification
result, and a replay report.

## Law R-3 — Harm stops the line

**Statement.** When harm occurs, or a credible harm signal is raised,
the robot must enter its safe state, preserve its evidence, notify
the accountable human role and the affected person's representative,
and must not resume the implicated behaviour until a human review
record closes the incident. Resumption is a human decision, recorded
as such.

**Rationale.** The first duty after harm is to stop further harm and
to make the facts available to the people affected. A robot that
quietly resumes the behaviour that hurt someone converts an incident
into a pattern.

**Testable acceptance requirement.**
- The behaviour declaration includes an incident protocol with:
  safe-state entry on harm, notification of both the accountable role
  and the affected person's representative, and resumption gated on a
  human review closure.
- Every incident record carries notification and review-closure
  fields; a behaviour resumption without a preceding closure record
  fails.

**Evidence required.** Incident records with notification timestamps
and review closures in the evidence log.
