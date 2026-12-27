# fw_workshop · Learn by running tests

Implement `runner` as the trusted owner of `workshop/check`. It evaluates a candidate without installing it. A model-generated file is untrusted even if the request originates at desk. Start with fixed fixtures and a fake executor. Never run generated Python in the ROS node.

## Build the bench

1. Have the operator register immutable suites. Each entry fixes a baseline digest, allowed changed paths, test image, exact argument vector, expected case IDs, time and resource limits, and independent evaluator version. Start with pure string or numeric functions. Keep the hidden cases and expected answers outside candidate access. Keep the trusted harness and registry outside model-writable storage.
2. Resolve candidate_id to a digest-verified bundle in a drop directory. A canonical manifest contains skill, trial and assessment IDs, baseline_id, proposed guidance or a list of path and content digests, and strategy. Verify every blob. Reject absolute paths, path traversal, links, device files, excess bytes and edits to tests, launch, credentials, policy or the evaluator.
3. For code, apply the overlay to a fresh copy inside a disposable offline VM prepared by the operator. Use an unprivileged user, read-only base, bounded scratch disk, CPU and memory limits, no network, no host mounts, no credentials, no vehicle devices and no ROS domain connection. Pass only sanitized inputs and collect bounded data through a narrow channel. Run the oracle outside the guest. Discard the VM after each candidate. Deny execution if isolation cannot be verified. A Python virtual environment alone cannot contain generated code.
4. For a textual lesson, run the same fixed input pairs with and without the lesson using the suite's pinned offline replay engine inside isolation. Supply only the rendered case, never the answer key. An exact comparator or operator-labeled rubric evaluates outputs. Unknown or subjective results require human evaluation before they can qualify. Keep the test runner independent of the deployed engine and prohibit external tool execution.
5. Produce a read-only canonical report with candidate_id, baseline_id, assessment ID, suite and evaluator hashes, seed, per-case results for both arms, timeouts, critical regressions, duration, available energy measurements and bounded diagnostics. Exclude secrets and private tests. Include a boolean eligibility decision computed from [school criteria](../fw_school/COOKBOOK.md). Hash and atomically publish it. Do not trust pass totals reported by a guest.

## Check action

Read the [definition](../fw_interfaces/TYPES.md). Require SURPLUS, a known suite, valid candidate and a wall limit capped at 600 s. Accept one job. Acquire the host background lock without waiting. Tutor releases its own lock before requesting Check. Use prepare, baseline, candidate, compare and teardown phases. Count completed case executions across both arms. Never send live logs or test secrets through feedback.

Monitor cancellation, mode and deadline from outside the guest. Terminate the guest on interruption, discard scratch, mark the run ineligible and release the lock even after failure. Return OK with candidate passed and failed counts plus report_id and a short summary for a fully evaluated run. Missing outcomes, crashes, empty suites and tampered outputs cannot pass. Return an explicit non-OK result for infrastructure failure. No branch, live file or model weight is changed.

## First challenge

Write a function that converts a nonnegative millisecond count to `HH:MM:SS.mmm` without wrapping at 24 hours. Test 0, 999, 1000, 60000 and 90061007. Keep a negative input and a long duration for independent testing. Use integer divmod. A solution passing only the sample cases must fail the next gate. Inject a hanging fixture, oversized output and a canceled run. Prove the baseline tree is byte-identical afterwards.
