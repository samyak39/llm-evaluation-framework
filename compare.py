"""Compare two exports of the LLM Agent Evaluation Pipeline without dropping failures."""
import argparse
import json
from pathlib import Path
from statistics import fmean


def index(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty JSON array of task results")
    tasks = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Every result must be an object")
        task = row.get("task_id")
        if not isinstance(task, str) or not task.strip() or task in tasks:
            raise ValueError(f"Missing or duplicate task ID: {task!r}")
        if type(row.get("resolved")) is not bool:
            raise ValueError(f"{task}: resolved must be a boolean")
        if type(row.get("turns")) is not int or row["turns"] < 0:
            raise ValueError(f"{task}: turns must be a nonnegative integer")
        tasks[task] = row
    return tasks


def compare(before, after):
    left, right = index(before), index(after)
    if left.keys() != right.keys():
        raise ValueError(f"Unpaired tasks: {sorted(left.keys() ^ right.keys())}")
    outcomes = {(False, True): "fixed", (True, False): "regressed",
                (True, True): "stable_pass", (False, False): "stable_fail"}
    result = {name: [] for name in outcomes.values()}
    for task in sorted(left):
        pair = left[task]["resolved"], right[task]["resolved"]
        result[outcomes[pair]].append(task)
    for name, run in (("baseline", left), ("candidate", right)):
        result[name] = {
            "resolved": sum(r["resolved"] for r in run.values()),
            "total": len(run),
            "mean_turns": round(fmean(r["turns"] for r in run.values()), 3),
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--fail-on-regression", action="store_true")
    args = parser.parse_args()
    try:
        report = compare(*(json.loads(p.read_text()) for p in (args.baseline, args.candidate)))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.fail_on_regression and report["regressed"]:
        raise SystemExit(1)
