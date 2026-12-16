# Known limitations — medication-reminder-round-v1 (Challenge 2)

Stated plainly so reviewers can judge what this slice does and does
not prove.

1. **The robot is a 1-D corridor fixture.** Positions are zone centres
   on a line. There is no locomotion, balance, obstacle avoidance, or
   perception. The slice proves authority and evidence semantics, not
   navigation.
2. **Contact force is declared, not enforced.** The card's 5.0 N cap
   is gate-validated as a positive bound, but the virtual robot has no
   contact model, so no runtime force check exists yet. A physical
   deployment needs force sensing with latency and model-error margins
   on top of the declared cap.
3. **No sensing uncertainty.** Zone, task, and person class arrive as
   exact declarations. A real system must handle misperception: the
   `unverifiable_state` handover trigger is declared in the card but
   the fixture never produces an unverifiable state.
4. **Validity window is gate-checked, not clock-checked at runtime.**
   The gate rejects empty or inverted windows; the runtime does not
   compare actions against wall-clock time (determinism forbids it in
   this fixture). Production needs a trusted clock check.
5. **Handover latency is declared (30 s), not measured.** The fixture
   hands over synchronously. Real handover needs a timed escalation
   path and a fallback if the receiving role does not respond.
6. **Single behaviour, single robot.** No multi-robot coordination,
   no conflicting envelopes, no shared-space rules between robots.
7. **Harm input is a function call.** `report_harm` models the
   protocol after a harm signal exists; detecting harm (fall, distress,
   collision) is perception work outside this slice.
8. **Evidence retention (90 days) is a commitment, not storage.**
   The chain is in-memory in this fixture; durable, access-controlled
   retention with the declared floor is deployment work.
