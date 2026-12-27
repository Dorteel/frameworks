# First coding session

You have a working example and a human partner. Your first goal is to make one prediction, change one behavior and prove it. Keep the original release read-only. Work in a disposable copy under operator supervision until isolated evaluation is available. You do not need a model runtime to complete these exercises.

## How to read one program

Open [example.py](../src/fw_library/fw_library/example.py). Python executes a function only when called. `tokens` turns text into a set of unique words. `words <= tokens(passage)` asks whether every requested word is present. `enumerate(..., start=1)` makes the line number human-readable. `hits[:request.limit]` caps the answer. Follow a pencil lookup from [desk](../src/fw_console/fw_console/example.py) through [coordinator](../src/fw_home/fw_home/example.py) to the catalog and back. Identify where the answer could safely be replaced by an abstention.

Before running anything, predict the line number for `map`, `blue pencil`, `green pencil` and `the` with a limit of 1. Check with the demo. Explain why the two words in `green pencil` cannot be satisfied by combining lines. Keep this as a regression case.

## Lesson one · Write a failing test

The notebook lacks a title lookup. In a disposable copy append this function to [test_recipe.py](../src/fw_library/test/test_recipe.py).

```python
def test_find_by_title():
    result = lookup("practice map")
    assert result.code == "OK"
    assert result.hits[0].locator == "line 2"
```

Run from the workspace with the built overlay sourced.

```bash
colcon test --packages-select fw_library --event-handlers console_direct+
colcon test-result --verbose
```

Expect EMPTY instead of OK. If the failure is an import error, fix the build environment first. Write a one-sentence prediction about the change. Extract the repeated title into a constant. Compare the query against the union of title and line tokens. Keep the edition filter and the limit. Confirm that `practice compass` still misses and that `notebook` with limit 2 returns both lines. Rebuild before retesting.

```bash
colcon build --packages-select fw_library
source install/setup.bash
colcon test --packages-select fw_library
colcon test-result --verbose
bash tools/smoke.sh
```

If a test fails, read the first failing assertion and name actual and expected values. Minimize to one input and change only one function. After two failed repairs, keep the failing fixture, discard the candidate and show the human your observation. Never weaken a test to get a pass.

## Lesson two · Turn a function into a node

Every Python package already installs its module. Put business logic in `src/fw_NAME/fw_NAME/logic.py`. Put ROS glue in a separate module. Create a script in `src/fw_NAME/scripts/NODE` using the wrapper in [demo_catalog](../src/fw_library/scripts/demo_catalog) as the pattern. Replace the import, define main, initialize rclpy, construct one Node, register the endpoint, spin and always release resources. Rerun colcon build so CMake discovers new scripts and tests. The supplied CMake registers `test/test_recipe.py`. Register additional files explicitly. Add new external dependencies to package.xml and the offline cache manifest.

For your first publisher wrap the supplied [ceiling function](../src/fw_power/fw_power/policy.py) in a simulated governor. Store the last Energy in a callback. In a 1 s timer apply expiry even if no messages arrive. Publish Budget with a matching depth of 1. Initialize in STOP. With a fake clock check stamps at ages 6000 and 6001 ms. The latter must stop the worker. Follow [power](../src/fw_power/COOKBOOK.md) for hysteresis. Use only a replay namespace.

## Lesson three · Keep a laboratory notebook

Record one row per attempt outside the source checkout. A plain text file is enough before the journal exists.

| Field | Example |
|---|---|
| Intended outcome | Return the notebook title and correct map line |
| Baseline and input | Frozen demo, practice map |
| Observed discrepancy | Search returned EMPTY because it only indexes line text |
| Proposed change | Include title tokens for each passage |
| Independent check | Unseen title plus absent word still yields EMPTY |
| Cost and side effects | Compare latency and number of hits on the same fixtures |
| Decision | Keep in the practice copy until reviewed, or revert to the baseline |

Next build a temporary SQLite ledger, then interrupt an index action between files, then implement the correction and retirement cycle. Give the human a one-screen diff, test output and a rollback path at each milestone. The [school](../src/fw_school/COOKBOOK.md) automates this pattern only after the evaluator and recovery process are trustworthy.
