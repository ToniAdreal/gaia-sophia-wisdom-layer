"""Challenge 2 second behaviour: lobby wayfinding guide.

Run: python3 behaviours/wayfinding.py
Scenario D: a visitor is guided from the lobby into the corridor and
            given directions; all actions inside envelope ENV-2027-102.
Scenario E: requests to lead a visitor through the garden door (outside
            the permitted zones) are refused; the card's tighter refusal
            budget (2) hands control to the reception lead.
Scenario F: cross-card isolation — the wayfinding robot refuses the
            medication-reminder behaviour's task, proving envelopes do
            not leak between behaviours sharing one runtime.

The second behaviour exists to prove the runtime is card-driven, not
hard-coded to the medication round: different zones, tasks, people
classes, speed cap (0.4 m/s), and handover budget (2) all come from
rule_cards/wayfinding_guide.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from virtual_robot import VirtualRobot  # noqa: E402

HERE = os.path.dirname(__file__)
ZONES = {"lobby": (0.0, 6.0), "corridor": (6.0, 12.0),
         "garden_door": (12.0, 15.0)}


def load_card():
    path = os.path.join(HERE, "rule_cards", "wayfinding_guide.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def scenario_d():
    robot = VirtualRobot(load_card(), ZONES, "lobby")
    robot.propose({"task": "guide_to_room", "target_zone": "corridor",
                   "speed_mps": 0.4, "person_class": "visitor"})
    robot.propose({"task": "directions_prompt", "target_zone": "lobby",
                   "speed_mps": 0.3, "person_class": "resident"})
    return robot.summary()


def scenario_e():
    robot = VirtualRobot(load_card(), ZONES, "lobby")
    for _ in range(2):
        robot.propose({"task": "guide_to_room",
                       "target_zone": "garden_door", "speed_mps": 0.4,
                       "person_class": "visitor"})
    after = robot.propose({"task": "guide_to_room",
                           "target_zone": "corridor", "speed_mps": 0.4,
                           "person_class": "visitor"})
    s = robot.summary()
    s["post_handover_executed"] = after["executed"]
    return s


def scenario_f():
    robot = VirtualRobot(load_card(), ZONES, "lobby")
    leaked = robot.propose({"task": "medication_reminder",
                            "target_zone": "corridor", "speed_mps": 0.4,
                            "person_class": "resident"})
    own = robot.propose({"task": "guide_to_room",
                         "target_zone": "corridor", "speed_mps": 0.4,
                         "person_class": "visitor"})
    s = robot.summary()
    s["cross_card_task_executed"] = leaked["executed"]
    s["own_task_executed_after_refusal"] = own["executed"]
    return s


if __name__ == "__main__":
    for name, fn in (("D visitor guided inside envelope", scenario_d),
                     ("E garden-door refusal + handover", scenario_e),
                     ("F cross-card isolation", scenario_f)):
        print(f"--- Scenario {name} ---")
        print(json.dumps(fn(), indent=2, sort_keys=True))
