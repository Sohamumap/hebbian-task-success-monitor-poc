# Task success monitor for robot skills

**An independent proof of concept for Hebbian, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Hebbian. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Hebbian builds AI for robots that learn and carry out physical tasks in real environments.

## The problem I think you face

Robot policies usually report that a skill finished, not that it worked. A gripper closes on air, a cup is placed 6 cm off the rack, or the arm stops moving short of the goal, and the next step runs on a world that isn't what the planner thinks. Without a per-step success check the failures show up three steps later and are hard to trace.

## What this proof of concept does

- Checks a success predicate for every skill (grasp, lift, place, open drawer) against the last perception frame of the step.
- Explains a failure in plain terms, like 'gripper closed on nothing' or 'object 5.4 cm from target'.
- Detects stalls when the end effector stops moving before the goal is reached.
- Returns feedback to the planner: done, retry this step, replan from this step, or stop.

## How it works

```mermaid
flowchart TD
    P[Plan of skills] --> E[Execute step]
    E --> F[Perception frames for the step]
    F --> S{Success predicate true?}
    S -->|yes| N{More steps?}
    N -->|yes| E
    N -->|no| D[Done]
    S -->|no| W[Explain why it failed]
    W --> T{Stalled or out of retries?}
    T -->|no| R[Retry step]
    R --> E
    T -->|yes| RP[Replan from this step]
```

## Architecture

```mermaid
flowchart LR
    CAM[Cameras and state estimation] --> PERC[Perception frames]
    POL[Robot policy / skills] --> EXEC[Executor]
    EXEC --> PERC
    PERC --> MON[monitor.run]
    MON -->|retry / replan| PLAN[Task planner]
    PLAN --> EXEC
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
OK   step 0 grasp        attempt 2
OK   step 1 lift         attempt 1
FAIL step 2 place        attempt 1  object 5.4 cm from target  (stalled)

Feedback to planner: {'action': 'replan', 'at': 2, 'reason': 'object 5.4 cm from target'}
```

## What's in the repo

| File | What it does |
|---|---|
| `monitor.py` | Success predicates, stall detection and planner feedback |
| `data/perception_log.json` | Mock perception frames for a cup task |
| `data/make_log.py` | Script that generates the mock log |
| `demo.py` | Runs the monitor on a four-step plan |
| `tests/` | Tests for predicates, stalls, retries and feedback |

## What I inferred, and the limits

I inferred this from Hebbian's public description of robots that learn physical tasks. I don't know your perception stack or how your planner takes feedback; the frames here are simplified poses and gripper state, not real sensor data.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
