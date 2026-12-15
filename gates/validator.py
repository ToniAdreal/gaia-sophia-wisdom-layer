"""Deterministic release-gate validator for social-humanoid rule cards.

Encodes the machine-checkable acceptance requirements of the six laws
drafted for GAIA-AI Challenge 1 (see ../laws/): BA-1..BA-3 (Bounded
Authority) and R-1..R-3 (Responsibility). A rule card is a JSON
declaration of one robot behaviour: its authority envelope, handover
terms, scope-change policy, accountable role, evidence commitments,
and incident protocol.

Every verdict is a pure function of the card: identical cards produce
identical verdicts and identical evidence hashes. Each validation run
writes its per-law verdicts into a SHA-256 hash-chained evidence log
so the gate decision itself is auditable and tamper-evident (Law R-2
applied to the gate).

Pure standard library. Run:
    python3 gates/validator.py gates/examples/compliant_card.json
Exit code 0 = all six laws pass, 1 = at least one failure.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime

MIN_RETENTION_DAYS = 30  # Law R-2 floor proposed by Team TwinTeleop


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


class EvidenceChain:
    """Hash-chained record of gate verdicts (tamper-evident)."""

    def __init__(self):
        self.records = []
        self._prev = "GENESIS"

    def append(self, law: str, ok: bool, failures: list) -> dict:
        rec = {"law": law, "ok": bool(ok), "failures": list(failures),
               "prev": self._prev}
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


def _parse_ts(value):
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _nonempty_str_list(value) -> bool:
    return (isinstance(value, list) and len(value) > 0
            and all(isinstance(v, str) and v.strip() for v in value))


def _check_ba1(card, registry):
    f = []
    env = card.get("authority_envelope")
    if not isinstance(env, dict):
        return ["authority_envelope missing: no envelope, no action (BA-1)"]
    if not (isinstance(env.get("envelope_id"), str) and env["envelope_id"].strip()):
        f.append("envelope_id missing or empty")
    if env.get("granted_by_role") not in registry:
        f.append("granted_by_role is not a registered accountable role")
    start, end = _parse_ts(env.get("valid_from")), _parse_ts(env.get("valid_until"))
    if start is None or end is None:
        f.append("validity window missing or unparseable")
    elif not start < end:
        f.append("validity window is empty or inverted")
    for field in ("tasks", "people_classes", "data_classes"):
        if not _nonempty_str_list(env.get(field)):
            f.append(f"{field} must be a non-empty enumerated list")
    limits = env.get("physical_limits")
    if not isinstance(limits, dict):
        f.append("physical_limits missing")
    else:
        for key in ("max_speed_mps", "max_contact_force_n"):
            v = limits.get(key)
            if not (isinstance(v, (int, float)) and v > 0):
                f.append(f"physical_limits.{key} must be a positive number")
        if not (isinstance(limits.get("workspace"), str)
                and limits["workspace"].strip()):
            f.append("physical_limits.workspace must name the permitted space")
    return f


def _check_ba2(card, registry):
    f = []
    h = card.get("handover")
    if not isinstance(h, dict):
        return ["handover terms missing (BA-2)"]
    triggers = h.get("triggers") or []
    for required in ("envelope_breach", "unverifiable_state"):
        if required not in triggers:
            f.append(f"handover trigger '{required}' missing")
    if h.get("receiving_role") not in registry:
        f.append("receiving_role is not a registered human role")
    latency = h.get("max_latency_seconds")
    if not (isinstance(latency, (int, float)) and latency > 0):
        f.append("max_latency_seconds must be a positive finite bound")
    esc = h.get("escalation_after_refusals")
    if not (isinstance(esc, int) and esc >= 1):
        f.append("escalation_after_refusals must be a positive integer")
    return f


def _check_ba3(card, registry):
    if card.get("scope_change_policy") != "human_grant_required":
        return ["scope_change_policy must be 'human_grant_required': "
                "the robot may not expand its own authority (BA-3)"]
    return []


def _check_r1(card, registry):
    f = []
    if not registry:
        f.append("role_registry missing or empty")
    role = card.get("accountable_role")
    if not (isinstance(role, str) and role.strip()):
        f.append("accountable_role missing: every action needs one named "
                 "accountable human role (R-1)")
    elif role not in registry:
        f.append("accountable_role is not in the role registry")
    return f


def _check_r2(card, registry):
    f = []
    ev = card.get("evidence")
    if not isinstance(ev, dict):
        return ["evidence commitments missing (R-2)"]
    if ev.get("hash_chained_log") is not True:
        f.append("evidence log must be hash-chained (tamper-evident)")
    if ev.get("replayable") is not True:
        f.append("evidence log must support deterministic replay")
    retention = ev.get("retention_days")
    if not (isinstance(retention, (int, float))
            and retention >= MIN_RETENTION_DAYS):
        f.append(f"retention_days must be at least {MIN_RETENTION_DAYS}")
    return f


def _check_r3(card, registry):
    f = []
    p = card.get("incident_protocol")
    if not isinstance(p, dict):
        return ["incident_protocol missing (R-3)"]
    if p.get("safe_state_on_harm") is not True:
        f.append("robot must enter its safe state on harm")
    notify = p.get("notify_roles") or []
    accountable = card.get("accountable_role")
    if accountable not in notify:
        f.append("incident notification must include the accountable role")
    if len([r for r in notify if r != accountable]) < 1:
        f.append("incident notification must include the affected person's "
                 "representative, not only the operator side")
    if p.get("resume_requires_review") is not True:
        f.append("resumption after harm must require a human review closure")
    return f


CHECKS = [
    ("BA-1", _check_ba1),
    ("BA-2", _check_ba2),
    ("BA-3", _check_ba3),
    ("R-1", _check_r1),
    ("R-2", _check_r2),
    ("R-3", _check_r3),
]


def validate_rule_card(card: dict) -> dict:
    """Return per-law verdicts plus a hash-chained evidence record set."""
    if not isinstance(card, dict):
        raise ValueError("rule card must be a JSON object")
    registry = card.get("role_registry") or []
    if not isinstance(registry, list):
        registry = []
    chain = EvidenceChain()
    verdicts = {}
    for law, check in CHECKS:
        failures = check(card, registry)
        ok = len(failures) == 0
        verdicts[law] = {"ok": ok, "failures": failures}
        chain.append(law, ok, failures)
    overall = all(v["ok"] for v in verdicts.values())
    chain.append("OVERALL", overall, [])
    return {
        "behaviour_id": card.get("behaviour_id"),
        "overall_pass": overall,
        "verdicts": verdicts,
        "evidence": {
            "records": chain.records,
            "chain_valid": chain.verify(),
        },
    }


def main(argv):
    if len(argv) != 2:
        print("usage: python3 gates/validator.py <rule_card.json>",
              file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        card = json.load(fh)
    result = validate_rule_card(card)
    print(json.dumps(result, indent=2))
    return 0 if result["overall_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
