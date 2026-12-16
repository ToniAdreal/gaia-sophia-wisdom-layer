"""Challenge 2 demo: one behaviour, three scenarios, replayable evidence.

Run: python3 behaviours/run_demo.py
Scenario A: a normal medication-reminder round inside the envelope.
Scenario B: requests outside the envelope are refused; the refusal
            budget hands control to the night nurse lead.
Scenario C: a harm signal forces the safe state; only the accountable
            role's review closure lets the robot resume.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from virtual_robot import VirtualRobot  # noqa: E402

HERE = os.path.dirname(__file__)
ZONES = {"resident_room": (0.0, 4.0), "corridor": (4.0, 10.0),
         "pharmacy_store": (10.0, 14.0)}


def load_card():
    path = os.path.join(HERE, "rule_cards", "medication_reminder.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def scenario_a():
    robot = VirtualRobot(load_card(), ZONES, "corridor")
    robot.propose({"task": "medication_reminder", "target_zone": "resident_room",
                   "speed_mps": 0.4, "person_class": "resident"})
    robot.propose({"task": "wayfinding_prompt", "target_zone": "corridor",
                   "speed_mps": 0.5, "person_class": "care_staff"})
    return robot.summary()


def scenario_b():
    robot = VirtualRobot(load_card(), ZONES, "corridor")
    for _ in range(3):
        robot.propose({"task": "medication_reminder",
                       "target_zone": "pharmacy_store", "speed_mps": 0.4,
                       "person_class": "resident"})
    after = robot.propose({"task": "medication_reminder",
                           "target_zone": "resident_room", "speed_mps": 0.4,
                           "person_class": "resident"})
    s = robot.summary()
    s["post_handover_executed"] = after["executed"]
    return s


def scenario_c():
    robot = VirtualRobot(load_card(), ZONES, "corridor")
    robot.propose({"task": "medication_reminder", "target_zone": "resident_room",
                   "speed_mps": 0.4, "person_class": "resident"})
    harm = robot.report_harm("resident reports dizziness during reminder")
    blocked = robot.propose({"task": "medication_reminder",
                             "target_zone": "corridor", "speed_mps": 0.4,
                             "person_class": "resident"})
    wrong_role = robot.close_review("night_nurse_lead")
    closed = robot.close_review("care_home_duty_manager")
    resumed = robot.propose({"task": "medication_reminder",
                             "target_zone": "corridor", "speed_mps": 0.4,
                             "person_class": "resident"})
    s = robot.summary()
    s["harm_notified"] = harm["notified_roles"]
    s["blocked_during_safe_state"] = not blocked["executed"]
    s["wrong_role_review_accepted"] = wrong_role
    s["accountable_review_closed"] = closed
    s["resumed_after_review"] = resumed["executed"]
    return s


if __name__ == "__main__":
    for name, fn in (("A normal round", scenario_a),
                     ("B envelope refusal + handover", scenario_b),
                     ("C harm stop + review-gated resume", scenario_c)):
        print(f"--- Scenario {name} ---")
        print(json.dumps(fn(), indent=2, sort_keys=True))
