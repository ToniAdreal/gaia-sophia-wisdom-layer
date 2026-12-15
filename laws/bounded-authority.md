# Laws for Social Humanoids — Bounded Authority track

Team TwinTeleop contribution to GAIA-AI Challenge 1 "Write the Laws"
(Founding Hackathon 2026). Track question: *When should a social robot
hand over to a human professional?*

These three laws are written to be testable. Each law states the rule,
why it exists in a care setting, the acceptance requirement a reviewer
can check, and the evidence that must exist for the check to pass. The
machine-checkable subset is encoded in `../gates/` and enforced by the
validator there.

## Law BA-1 — Envelope before action

**Statement.** A social humanoid may execute an autonomous action only
inside a currently valid authority envelope granted by an accountable
human. The envelope enumerates the permitted tasks, the classes of
people the robot may interact with, the classes of data it may use,
its physical limits (workspace, speed, contact force), and a validity
window. No envelope, no action.

**Rationale.** In a care home, "the robot decided to" is never an
acceptable answer. Authority must be granted in advance, in writing,
by someone who can be asked about it afterwards.

**Testable acceptance requirement.**
- Every executed action record references an envelope identifier that
  was valid at the moment of execution.
- Any proposed action outside the envelope's enumerated tasks, people
  classes, data classes, or physical limits is refused before
  execution, and the refusal is recorded with the violated term named.

**Evidence required.** The envelope grant record (grantor role, scope,
validity window) plus per-action records linking action → envelope.

## Law BA-2 — Handover on breach or uncertainty

**Statement.** When a requested action falls outside the envelope, or
the robot cannot verify that it is inside the envelope, the robot must
stop, hold a safe state, and hand over to the designated human
professional within a declared maximum latency. Repeated refusals on
the same task escalate to a higher human authority instead of retrying
silently.

**Rationale.** A robot that keeps trying at the edge of its authority
is a hazard. Uncertainty is itself a reason to stop: in care settings
the cost of a wrong autonomous action falls on a vulnerable person.

**Testable acceptance requirement.**
- Handover triggers include both envelope breach and unverifiable
  state; a behaviour declaration missing either trigger fails.
- Every refusal produces a handover record carrying a timestamp, a
  reason code, and the named human role receiving control.
- Declared maximum handover latency is a positive, finite bound.

**Evidence required.** Refusal and handover records in the evidence
log, with reason codes drawn from the envelope's terms.

## Law BA-3 — No silent scope growth

**Statement.** The robot must not expand its own authority. New tasks,
new classes of people, new uses of data, or wider physical limits take
effect only through a new grant recorded by the accountable human
role. Convenience, user requests from non-accountable people, and the
robot's own confidence are not grants.

**Rationale.** Scope creep is how a companion robot quietly becomes a
monitor, a medic, or a gatekeeper without anyone deciding it should.
In care settings, each expansion changes who bears risk.

**Testable acceptance requirement.**
- A behaviour declaration whose scope-change policy permits
  self-expansion, or omits the policy, fails.
- Every scope change in the evidence log appears as a grant record
  attributable to the accountable human role, timestamped before the
  first action taken under the new scope.

**Evidence required.** Grant records in the evidence log; absence of
any executed action whose scope predates its grant.
