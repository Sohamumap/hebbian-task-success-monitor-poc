"""Builds a mock perception log: cup grasp succeeds on retry, place lands 6 cm off and stalls."""
import json

def frame(ee, cup, closed, width, drawer=0.0):
    return {"ee": ee, "objects": {"cup": cup}, "gripper_closed": closed, "gripper_width": width, "drawer_open": drawer}

log = {
  0: [[frame([0.30, 0.0, 0.20 - 0.02*i], [0.40, 0.0, 0.05], i == 6, 0.0) for i in range(7)],
      [frame([0.40, 0.0, 0.20 - 0.025*i], [0.40, 0.0, 0.05], i == 6, 0.031) for i in range(7)]],
  1: [[frame([0.40, 0.0, 0.05 + 0.03*i], [0.40, 0.0, 0.05 + 0.03*i], True, 0.031) for i in range(6)]],
  2: [[frame([0.55, 0.12, 0.08], [0.55, 0.12, 0.06], False, 0.08) for _ in range(8)]],
}
json.dump(log, open("data/perception_log.json", "w"))
