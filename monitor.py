"""Task success monitor for robot skills.

A robot runs a plan of steps ("grasp cup", "place in rack"). After each step, a success
predicate is checked against perception frames (object poses, gripper state). The monitor
reports which step failed and why, detects stalls (no progress for N frames) and returns
feedback the planner can use to retry or replan, instead of the robot assuming success."""
import math


def dist(a, b):
    return math.dist(a, b)


PREDICATES = {
    "grasp": lambda f, s: f["gripper_closed"] and f["gripper_width"] > 0.005 and dist(f["objects"][s["object"]], f["ee"]) < 0.04,
    "lift": lambda f, s: f["objects"][s["object"]][2] > s.get("min_height", 0.10),
    "place": lambda f, s: dist(f["objects"][s["object"]][:2], s["target"][:2]) < s.get("tol", 0.03) and not f["gripper_closed"],
    "open_drawer": lambda f, s: f["drawer_open"] > s.get("min_open", 0.15),
}

WHY = {
    "grasp": lambda f, s: "gripper closed on nothing" if f["gripper_closed"] and f["gripper_width"] <= 0.005 else "object not in gripper",
    "lift": lambda f, s: f"object at {f['objects'][s['object']][2]:.2f} m, needs {s.get('min_height', 0.10):.2f} m",
    "place": lambda f, s: f"object {dist(f['objects'][s['object']][:2], s['target'][:2])*100:.1f} cm from target",
    "open_drawer": lambda f, s: f"drawer open {f['drawer_open']*100:.0f} cm",
}


def check_step(step, frames, stall_frames=5, eps=0.002):
    """frames: perception frames recorded during this step. Returns dict with ok/why/stalled."""
    final = frames[-1]
    ok = PREDICATES[step["skill"]](final, step)
    stalled = False
    if not ok and len(frames) > stall_frames:
        tail = frames[-stall_frames:]
        ee_moves = [dist(tail[i]["ee"], tail[i + 1]["ee"]) for i in range(len(tail) - 1)]
        stalled = max(ee_moves) < eps
    return {"ok": ok, "why": None if ok else WHY[step["skill"]](final, step), "stalled": stalled}


def run(plan, log, max_retries=1):
    """log: {step_index: [attempt frames, ...]}. Returns per-step report and planner feedback."""
    report = []
    for i, step in enumerate(plan):
        attempts = log.get(i, [])
        result = None
        for n, frames in enumerate(attempts[: max_retries + 1]):
            result = check_step(step, frames)
            result["attempt"] = n + 1
            if result["ok"]:
                break
        if result is None:
            report.append({"step": i, "skill": step["skill"], "ok": False, "why": "never executed"})
            return report, {"action": "stop", "at": i}
        report.append(dict(step=i, skill=step["skill"], **result))
        if not result["ok"]:
            action = "replan" if result["stalled"] or result["attempt"] > max_retries else "retry"
            return report, {"action": action, "at": i, "reason": result["why"]}
    return report, {"action": "done"}
