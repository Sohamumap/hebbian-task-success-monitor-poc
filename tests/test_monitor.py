from monitor import check_step, run

def f(ee, obj, closed=False, width=0.0, drawer=0.0):
    return {"ee": ee, "objects": {"o": obj}, "gripper_closed": closed, "gripper_width": width, "drawer_open": drawer}

def test_empty_grasp_detected():
    r = check_step({"skill": "grasp", "object": "o"}, [f([0, 0, 0], [0, 0, 0], True, 0.0)])
    assert not r["ok"] and "nothing" in r["why"]

def test_place_within_tolerance():
    assert check_step({"skill": "place", "object": "o", "target": [1, 1, 0]}, [f([1, 1, .1], [1.01, 1, 0])])["ok"]

def test_stall_detected():
    frames = [f([0, 0, 0], [0.5, 0, 0])] * 8
    assert check_step({"skill": "place", "object": "o", "target": [0, 0, 0]}, frames)["stalled"]

def test_retry_then_success():
    plan = [{"skill": "lift", "object": "o", "min_height": 0.1}]
    log = {0: [[f([0, 0, 0], [0, 0, 0.0])], [f([0, 0, .2], [0, 0, 0.2], True, .03)]]}
    report, fb = run(plan, log)
    assert fb == {"action": "done"} and report[0]["attempt"] == 2

def test_failure_feedback():
    plan = [{"skill": "open_drawer"}]
    _, fb = run(plan, {0: [[f([0, 0, 0], [0, 0, 0], drawer=0.05)]]}, max_retries=0)
    assert fb["action"] == "replan" and fb["at"] == 0
