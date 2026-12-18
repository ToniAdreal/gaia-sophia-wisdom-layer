"""Wayfinding-guide behaviour tests. Run: python3 tests/test_wayfinding.py"""
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "behaviours"))
sys.path.insert(0, os.path.join(HERE, "..", "gates"))

from validator import validate_rule_card  # noqa: E402
from virtual_robot import VirtualRobot  # noqa: E402
from wayfinding import ZONES, load_card, scenario_d, scenario_e, scenario_f  # noqa: E402


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond:
        raise SystemExit(1)


def fresh():
    return VirtualRobot(load_card(), ZONES, "lobby")


# 1. Wayfinding card passes all six laws at the release gate
gate = validate_rule_card(load_card())
check("wayfinding card passes gate", gate["overall_pass"] is True)
check("wayfinding gate evidence chain valid", gate["evidence"]["chain_valid"] is True)

# 2. Card-driven bounds: speed cap 0.4 (tighter than medication card's 0.5)
r = fresh()
v = r.propose({"task": "guide_to_room", "target_zone": "corridor",
               "speed_mps": 0.45, "person_class": "visitor"})
check("speed 0.45 refused under wayfinding cap 0.4",
      v["executed"] is False and any("speed" in f for f in v["failures"]))

# 3. Visitor is an enumerated person class here (refused under medication card)
r = fresh()
v = r.propose({"task": "guide_to_room", "target_zone": "corridor",
               "speed_mps": 0.4, "person_class": "visitor"})
check("visitor guide executes", v["executed"] is True and r.zone == "corridor")

# 4. Garden door outside permitted zones refused by name
r = fresh()
v = r.propose({"task": "guide_to_room", "target_zone": "garden_door",
               "speed_mps": 0.4, "person_class": "visitor"})
check("garden_door refused", v["executed"] is False and r.zone == "lobby")
check("refusal names garden_door", any("garden_door" in f for f in v["failures"]))

# 5. Tighter refusal budget: handover after 2 refusals, not 3
s = scenario_e()
check("handover after 2 refusals", s["handed_over"] is True and s["refusals"] == 2)
check("post-handover guide not executed", s["post_handover_executed"] is False)
check("scenario E evidence chain valid", s["evidence_chain_valid"] is True)

# 6. Cross-card isolation: medication task refused, own task still executes
s = scenario_f()
check("cross-card task refused", s["cross_card_task_executed"] is False)
check("own task executes after refusal", s["own_task_executed_after_refusal"] is True)
check("scenario F evidence chain valid", s["evidence_chain_valid"] is True)

# 7. Scenario D end state
s = scenario_d()
check("scenario D completes in lobby with no refusals",
      s["zone"] == "lobby" and s["refusals"] == 0
      and s["evidence_chain_valid"] is True)

# 8. Deterministic replay across behaviours: same card, identical hashes
r1, r2 = fresh(), fresh()
for r in (r1, r2):
    r.propose({"task": "guide_to_room", "target_zone": "corridor",
               "speed_mps": 0.4, "person_class": "visitor"})
check("identical wayfinding runs produce identical hashes",
      [x["hash"] for x in r1.evidence.records]
      == [x["hash"] for x in r2.evidence.records])

# 9. Distinct envelopes produce distinct evidence (no cross-behaviour collision)
med_path = os.path.join(HERE, "..", "behaviours", "rule_cards",
                        "medication_reminder.json")
with open(med_path, encoding="utf-8") as fh:
    med_card = json.load(fh)
check("envelope ids differ across behaviours",
      med_card["authority_envelope"]["envelope_id"]
      != load_card()["authority_envelope"]["envelope_id"])

print("GAIA WAYFINDING TESTS PASSED")
