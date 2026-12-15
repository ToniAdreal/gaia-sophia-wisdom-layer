"""Gate validator tests. Run: python3 tests/test_gates.py (exit 0 = pass)."""
import copy
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gates"))

from validator import EvidenceChain, validate_rule_card  # noqa: E402

HERE = os.path.dirname(__file__)
EXAMPLES = os.path.join(HERE, "..", "gates", "examples")


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond:
        raise SystemExit(1)


def load(name):
    with open(os.path.join(EXAMPLES, name), encoding="utf-8") as fh:
        return json.load(fh)


compliant = load("compliant_card.json")

# 1. Compliant card passes all six laws, evidence chain valid
res = validate_rule_card(compliant)
check("compliant card passes overall", res["overall_pass"] is True)
check("compliant card passes every law",
      all(v["ok"] for v in res["verdicts"].values()))
check("gate evidence chain valid", res["evidence"]["chain_valid"] is True)
check("gate evidence has 7 records (6 laws + overall)",
      len(res["evidence"]["records"]) == 7)


def fails_exactly(card, law):
    r = validate_rule_card(card)
    failed = [k for k, v in r["verdicts"].items() if not v["ok"]]
    return failed == [law] and r["overall_pass"] is False


# 2. BA-1: inverted validity window fails BA-1 only
card = copy.deepcopy(compliant)
card["authority_envelope"]["valid_until"] = "2027-01-01T00:00:00Z"
check("BA-1 inverted window fails BA-1 only", fails_exactly(card, "BA-1"))

# 3. BA-1: unenumerated tasks fail BA-1 only
card = copy.deepcopy(compliant)
card["authority_envelope"]["tasks"] = []
check("BA-1 empty task scope fails BA-1 only", fails_exactly(card, "BA-1"))

# 4. BA-2: missing unverifiable_state trigger fails BA-2 only
card = copy.deepcopy(compliant)
card["handover"]["triggers"] = ["envelope_breach"]
check("BA-2 missing uncertainty trigger fails BA-2 only",
      fails_exactly(card, "BA-2"))

# 5. BA-2: non-positive latency bound fails BA-2 only
card = copy.deepcopy(compliant)
card["handover"]["max_latency_seconds"] = 0
check("BA-2 zero latency bound fails BA-2 only", fails_exactly(card, "BA-2"))

# 6. BA-3: self-expansion policy fails BA-3 only (file example)
check("BA-3 self_expand example fails BA-3 only",
      fails_exactly(load("violating_self_expand.json"), "BA-3"))

# 7. R-1: unregistered accountable role fails R-1 only
card = copy.deepcopy(compliant)
card["accountable_role"] = "the_system"
card["incident_protocol"]["notify_roles"] = [
    "the_system", "resident_representative"]
check("R-1 unregistered role fails R-1 only", fails_exactly(card, "R-1"))

# 8. R-2: short retention fails R-2 only
card = copy.deepcopy(compliant)
card["evidence"]["retention_days"] = 7
check("R-2 short retention fails R-2 only", fails_exactly(card, "R-2"))

# 9. R-2: non-replayable log fails R-2 only
card = copy.deepcopy(compliant)
card["evidence"]["replayable"] = False
check("R-2 non-replayable log fails R-2 only", fails_exactly(card, "R-2"))

# 10. R-3: resume without review fails R-3 only
card = copy.deepcopy(compliant)
card["incident_protocol"]["resume_requires_review"] = False
check("R-3 resume without review fails R-3 only", fails_exactly(card, "R-3"))

# 11. R-3: operator-only notification fails R-3 only
card = copy.deepcopy(compliant)
card["incident_protocol"]["notify_roles"] = ["care_home_duty_manager"]
check("R-3 operator-only notification fails R-3 only",
      fails_exactly(card, "R-3"))

# 12. Determinism: same card, identical verdicts and evidence hashes
a = validate_rule_card(compliant)
b = validate_rule_card(compliant)
check("deterministic verdicts", a["verdicts"] == b["verdicts"])
check("deterministic evidence hashes",
      [r["hash"] for r in a["evidence"]["records"]]
      == [r["hash"] for r in b["evidence"]["records"]])

# 13. Tamper detection on the gate's own evidence chain
chain = EvidenceChain()
chain.append("BA-1", True, [])
chain.append("R-2", False, ["retention too short"])
check("chain valid before tamper", chain.verify())
chain.records[0]["ok"] = False
check("tamper breaks chain", not chain.verify())

# 14. CLI exit codes
validator = os.path.join(HERE, "..", "gates", "validator.py")
ok_run = subprocess.run(
    [sys.executable, validator, os.path.join(EXAMPLES, "compliant_card.json")],
    capture_output=True, text=True)
check("CLI exits 0 on compliant card", ok_run.returncode == 0)
bad_run = subprocess.run(
    [sys.executable, validator,
     os.path.join(EXAMPLES, "violating_self_expand.json")],
    capture_output=True, text=True)
check("CLI exits 1 on violating card", bad_run.returncode == 1)
check("CLI names the violated law",
      '"BA-3"' in bad_run.stdout and "human_grant_required" in bad_run.stdout)

print("GAIA GATE TESTS PASSED")
