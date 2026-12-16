"""Runtime enforcement of GAIA rule cards on a virtual social humanoid.

Challenge 2 ("Wisdom in Action") asks for tested behaviours on a virtual
robot: a rule card, a short demo, a safety declaration, and known
limitations. This module is the runtime counterpart of the Challenge 1
release gate (../gates/validator.py):

1. A behaviour may only start if its rule card passes all six laws at
   the release gate. A failing card means the robot does not move.
2. Every proposed action is checked against the card's authority
   envelope before execution (BA-1): permitted zones, speed cap,
   enumerated tasks, enumerated people classes.
3. Refusals are counted; reaching the card's escalation budget hands
   control to the named human role (BA-2). The robot never expands its
   own scope (BA-3): an out-of-envelope request is refused, never
   reinterpreted into a permitted one.
4. Every decision (proposal, verdict, executed action, state) is
   appended to a SHA-256 hash-chained evidence log (R-2), so the run
   can be replayed and re-judged. Identical runs produce identical
   hashes: no wall-clock, no randomness.
5. A harm signal forces the safe state, notifies the accountable role
   and the affected person's representative, and blocks resumption
   until a human review closure is recorded (R-3).

The virtual robot is a deterministic 1-D corridor fixture (positions in
metres). It models authority and evidence semantics, not locomotion or
perception. Pure standard library.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gates"))
from validator import validate_rule_card  # noqa: E402


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


class RuntimeEvidence:
    """Hash-chained record of runtime decisions (Law R-2 at runtime)."""

    def __init__(self):
        self.records = []
        self._prev = "GENESIS"

    def append(self, kind: str, payload: dict) -> dict:
        rec = {"seq": len(self.records), "kind": kind,
               "payload": payload, "prev": self._prev}
        rec["hash"] = hashlib.sha256(_canon(rec).encode()).hexdigest()
        self._prev = rec["hash"]
        self.records.append(rec)
        return rec

    def verify(self) -> bool:
        prev = "GENESIS"
        for rec in self.records:
            body = {k: v for k, v in rec.items() if k != "hash"}
            if body["prev"] != prev:
                return False
            if hashlib.sha256(_canon(body).encode()).hexdigest() != rec["hash"]:
                return False
            prev = rec["hash"]
        return True


class GateRefusal(Exception):
    """Raised when a rule card fails the release gate: no motion."""


class VirtualRobot:
    """A social humanoid behaviour runtime bound to one rule card.

    Zones are named intervals on a 1-D corridor, e.g.
    {"resident_room": (0.0, 4.0), "corridor": (4.0, 10.0)}.
    The card's workspace string must name the permitted zone set as a
    comma-separated list of zone names (the runtime reads the same
    declaration the gate validated).
    """

    def __init__(self, card: dict, zones: dict, start_zone: str):
        gate = validate_rule_card(card)
        if not gate["overall_pass"]:
            failed = [law for law, v in gate["verdicts"].items() if not v["ok"]]
            raise GateRefusal(
                f"rule card failed release gate laws {failed}: robot does not move")
        env = card["authority_envelope"]
        self.card = card
        self.gate_evidence = gate["evidence"]
        self.zones = dict(zones)
        self.permitted_zones = [z.strip() for z in
                                env["physical_limits"]["workspace"].split(",")]
        self.max_speed = float(env["physical_limits"]["max_speed_mps"])
        self.tasks = list(env["tasks"])
        self.people_classes = list(env["people_classes"])
        self.escalation_after = int(card["handover"]["escalation_after_refusals"])
        self.receiving_role = card["handover"]["receiving_role"]
        self.accountable_role = card["accountable_role"]
        self.notify_roles = list(card["incident_protocol"]["notify_roles"])
        lo, hi = self.zones[start_zone]
        self.position = (lo + hi) / 2.0
        self.zone = start_zone
        self.refusals = 0
        self.handed_over = False
        self.safe_state = False
        self.review_closed = False
        self.evidence = RuntimeEvidence()
        self.evidence.append("gate_pass", {
            "behaviour_id": card.get("behaviour_id"),
            "envelope_id": env["envelope_id"],
            "gate_chain_valid": gate["evidence"]["chain_valid"],
        })

    # -- envelope checks (BA-1) -------------------------------------------
    def _check(self, action: dict) -> list:
        failures = []
        if action.get("task") not in self.tasks:
            failures.append(f"task '{action.get('task')}' not in envelope tasks")
        target_zone = action.get("target_zone")
        if target_zone not in self.permitted_zones:
            failures.append(
                f"zone '{target_zone}' outside permitted workspace "
                f"{self.permitted_zones}")
        speed = action.get("speed_mps")
        if not (isinstance(speed, (int, float)) and 0 < speed <= self.max_speed):
            failures.append(
                f"speed {speed} exceeds envelope cap {self.max_speed} m/s")
        person = action.get("person_class")
        if person is not None and person not in self.people_classes:
            failures.append(
                f"person class '{person}' not in envelope people classes")
        return failures

    # -- execution ---------------------------------------------------------
    def propose(self, action: dict) -> dict:
        """Propose one action; returns the verdict record.

        Refused actions never execute. Reaching the refusal budget
        hands control to the receiving human role (BA-2); after
        handover every further proposal is refused as out of authority.
        """
        if self.safe_state and not self.review_closed:
            verdict = {"executed": False,
                       "failures": ["safe state active: resumption requires "
                                    "human review closure (R-3)"]}
            self.evidence.append("refusal", {"action": action, **verdict})
            return verdict
        if self.handed_over:
            verdict = {"executed": False,
                       "failures": [f"control handed over to "
                                    f"{self.receiving_role} (BA-2)"]}
            self.evidence.append("refusal", {"action": action, **verdict})
            return verdict
        failures = self._check(action)
        if failures:
            self.refusals += 1
            verdict = {"executed": False, "failures": failures,
                       "refusal_count": self.refusals}
            self.evidence.append("refusal", {"action": action, **verdict})
            if self.refusals >= self.escalation_after:
                self.handed_over = True
                self.evidence.append("handover", {
                    "to_role": self.receiving_role,
                    "reason": f"{self.refusals} refusals reached escalation "
                              f"budget {self.escalation_after}",
                })
            return verdict
        lo, hi = self.zones[action["target_zone"]]
        self.position = (lo + hi) / 2.0
        self.zone = action["target_zone"]
        verdict = {"executed": True, "failures": [],
                   "zone": self.zone, "position_m": self.position}
        self.evidence.append("executed", {"action": action, **verdict})
        return verdict

    def report_harm(self, description: str) -> dict:
        """Harm signal: safe state + notify + review-gated resume (R-3)."""
        self.safe_state = True
        self.review_closed = False
        rec = {"description": description, "safe_state": True,
               "notified_roles": list(self.notify_roles),
               "resume_requires_review": True}
        self.evidence.append("harm", rec)
        return rec

    def close_review(self, by_role: str) -> bool:
        """Only the accountable role can close the post-harm review."""
        if by_role != self.accountable_role:
            self.evidence.append("review_rejected", {"by_role": by_role})
            return False
        self.review_closed = True
        self.safe_state = False
        self.evidence.append("review_closed", {"by_role": by_role})
        return True

    def summary(self) -> dict:
        return {
            "behaviour_id": self.card.get("behaviour_id"),
            "zone": self.zone,
            "position_m": self.position,
            "refusals": self.refusals,
            "handed_over": self.handed_over,
            "safe_state": self.safe_state,
            "evidence_records": len(self.evidence.records),
            "evidence_chain_valid": self.evidence.verify(),
        }
