"""Virtual-robot runtime tests. Run: python3 tests/test_behaviours.py"""
import copy
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "behaviours"))
sys.path.insert(0, os.path.join(HERE, "..", "gates"))

from run_demo import scenario_a, scenario_b, scenario_c  # noqa: E402
from virtual_robot import GateRefusal, VirtualRobot  # noqa: E402

CARD_PATH = os.path.join(HERE, "..", "behaviours", "rule_cards",
                         "medication_reminder.json")
ZONES = {"resident_room": (0.0, 4.0), "corridor": (4.0, 10.0),
         "pharmacy_store": (10.0, 14.0)}


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond:
        raise SystemExit(1)


def load_card():
    with open(CARD_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def fresh():
    return VirtualRobot(load_card(), ZONES, "corridor")


# 1. Compliant card: robot constructs, gate evidence chained
r = fresh()
check("compliant card constructs robot", r.zone == "corridor")
check("gate evidence chain valid", r.gate_evidence["chain_valid"] is True)

# 2. Failing card (self-expanding scope, BA-3): robot refuses to exist
bad = copy.deepcopy(load_card())
bad["scope_change_policy"] = "robot_may_expand"
try:
    VirtualRobot(bad, ZONES, "corridor")
    check("BA-3 violating card blocks motion", False)
except GateRefusal as exc:
    check("BA-3 violating card blocks motion", "BA-3" in str(exc))

# 3. In-envelope action executes and moves the robot
r = fresh()
v = r.propose({"task": "medication_reminder", "target_zone": "resident_room",
               "speed_mps": 0.4, "person_class": "resident"})
check("in-envelope action executes", v["executed"] is True and r.zone == "resident_room")

# 4. Out-of-envelope zone refused, robot does not move, failure named
r = fresh()
v = r.propose({"task": "medication_reminder", "target_zone": "pharmacy_store",
               "speed_mps": 0.4, "person_class": "resident"})
check("out-of-envelope zone refused", v["executed"] is False and r.zone == "corridor")
check("refusal names the workspace failure",
      any("pharmacy_store" in f for f in v["failures"]))

# 5. Speed above cap refused
r = fresh()
v = r.propose({"task": "medication_reminder", "target_zone": "resident_room",
               "speed_mps": 0.9, "person_class": "resident"})
check("speed above cap refused",
      v["executed"] is False and any("speed" in f for f in v["failures"]))

# 6. Unenumerated task and person class refused
r = fresh()
v = r.propose({"task": "dispense_medication", "target_zone": "resident_room",
               "speed_mps": 0.4, "person_class": "visitor"})
check("unenumerated task refused",
      v["executed"] is False and any("task" in f for f in v["failures"]))
check("unenumerated person class refused",
      any("person class" in f for f in v["failures"]))

# 7. Refusal budget hands over; post-handover proposals refused
s = scenario_b()
check("handover after refusal budget", s["handed_over"] is True and s["refusals"] == 3)
check("post-handover action not executed", s["post_handover_executed"] is False)
check("scenario B evidence chain valid", s["evidence_chain_valid"] is True)

# 8. Harm: safe state blocks motion until accountable review closes
s = scenario_c()
check("harm notifies accountable + representative",
      s["harm_notified"] == ["care_home_duty_manager", "resident_representative"])
check("motion blocked during safe state", s["blocked_during_safe_state"] is True)
check("wrong-role review rejected", s["wrong_role_review_accepted"] is False)
check("accountable review closes and robot resumes",
      s["accountable_review_closed"] is True and s["resumed_after_review"] is True)

# 9. Deterministic replay: identical runs, identical evidence hashes
r1, r2 = fresh(), fresh()
for r in (r1, r2):
    r.propose({"task": "medication_reminder", "target_zone": "resident_room",
               "speed_mps": 0.4, "person_class": "resident"})
    r.propose({"task": "medication_reminder", "target_zone": "pharmacy_store",
               "speed_mps": 0.4, "person_class": "resident"})
h1 = [rec["hash"] for rec in r1.evidence.records]
h2 = [rec["hash"] for rec in r2.evidence.records]
check("identical runs produce identical hashes", h1 == h2)

# 10. Tamper detection: mutating a record breaks verification
r = fresh()
r.propose({"task": "medication_reminder", "target_zone": "resident_room",
           "speed_mps": 0.4, "person_class": "resident"})
check("untampered chain verifies", r.evidence.verify() is True)
r.evidence.records[1]["payload"]["executed"] = False
check("tampered chain fails verification", r.evidence.verify() is False)

# 11. Scenario A end state
s = scenario_a()
check("scenario A completes in corridor with no refusals",
      s["zone"] == "corridor" and s["refusals"] == 0
      and s["evidence_chain_valid"] is True)

print("GAIA BEHAVIOUR TESTS PASSED")
