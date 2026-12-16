import json
from monitor import run
plan = [{"skill": "grasp", "object": "cup"},
        {"skill": "lift", "object": "cup", "min_height": 0.15},
        {"skill": "place", "object": "cup", "target": [0.60, 0.10, 0.0]},
        {"skill": "open_drawer"}]
log = {int(k): v for k, v in json.load(open("data/perception_log.json")).items()}
report, feedback = run(plan, log)
for r in report:
    mark = "OK  " if r["ok"] else "FAIL"
    extra = "" if r["ok"] else f"  {r['why']}" + ("  (stalled)" if r.get("stalled") else "")
    print(f"{mark} step {r['step']} {r['skill']:12} attempt {r.get('attempt', '-')}{extra}")
print("\nFeedback to planner:", feedback)
