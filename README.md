# Compare coding agent runs

Find regressions and fixes hidden by equal pass rates in two coding agent runs.

```mermaid
flowchart LR
  A["Two JSON exports"] --> B["Pair by task ID"] --> C["Report changed outcomes"]
```

## Run the example

Use Python 3.11 or 3.12 from the repository root.

```bash
python3 compare.py baseline.json candidate.json
```

Both sample runs resolve two of three tasks. The candidate fixes `format` but breaks `divide`. A pass rate alone misses that swap.

## Use your own data

Save two copies of `trajectory_output.json` from the [agent evaluation pipeline](https://github.com/samyak39/llm-agent-eval-pipeline). Run `python3 compare.py before.json after.json --fail-on-regression` in CI. Exit codes are 0 for success, 1 for a detected regression with the flag enabled and 2 for invalid input.

Each JSON file contains a list of objects with unique string `task_id`, boolean `resolved` and nonnegative integer `turns`. Order does not matter. Unpaired tasks cause a hard error. The report measures one attempt per task, so repeat runs before drawing conclusions about a stochastic agent.

## Example output

```text
{
  "fixed": [
    "format"
  ],
  "regressed": [
    "divide"
  ],
  "stable_pass": [
    "round"
  ],
  "stable_fail": [],
  "baseline": {
    "resolved": 2,
    "total": 3,
    "mean_turns": 5.0
  },
  "candidate": {
    "resolved": 2,
    "total": 3,
    "mean_turns": 4.0
  }
}
```

## Run tests

```bash
python3 -m unittest discover -v
```
