# fw_memory · Distinguish an experience from a lesson

Implement one `journal` node. Use [Trial, Lesson and memory schemas](../fw_interfaces/TYPES.md) and [shared transaction rules](../../docs/CONTRACTS.md). First write a pure SQLite repository with a temporary database per test. Connect ROS only once conflicting retries, restarts and retirement work.

## Tables and retention

Create tables trials, assessments, lessons and decisions with their named IDs as primary keys. Use foreign keys back to their parents. Store a local sequence, optional wall time and canonical body digest on every write. Index trials by skill and sequence, assessments by trial and sequence, decisions by lesson and sequence. One writer serializes transitions. Keep state history append-only. A read model may cache current state in the same transaction.

Record a concise goal, submitted answer or patch summary, actual observable result and evidence references. Do not retain hidden reasoning, private material by default, raw prompts or keys. Give the operator a private-session switch that suppresses recording and study. Bound raw episodes by count and storage. Pin evidence for pending or active lessons. At quota archive unpinned records only after verified backup and operator retention policy. Otherwise decline recording visibly.

## Five handlers

1. **memory/record · Record** — Accept only coordinator trials. Require a registered skill, task and unique trial IDs, goal, attempt and observation. Multiple attempts may share task_id. The evidence_id is a digest of a local evidence manifest, empty if no external evidence. Bind version_id to the active model, prompt and tool configuration manifest. Insert once. This is a report of what happened, without a correctness verdict.
2. **memory/assess · Assess** — Accept desk verdict `pass`, `fail` or `unknown` against an existing trial. A correction is optional, required for a human failure. New assessments supersede earlier verdicts by local sequence. Keep old evidence auditable. A new contradicting assessment suspends guidance derived from that trial pending review. Never use a model's own confidence as an assessment.
3. **memory/recall · Recall** — Require skill and limit 1..4. Empty trial_id selects most recent in scope. An exact ID must match that skill. Return parallel trial, assessment ID, verdict and correction arrays of equal length, using an empty assessment ID, unknown verdict and empty correction for unassessed attempts. Independently return up to limit recent active lessons for the skill. No rows at all gives EMPTY. Do not inject a pending hypothesis. A trial query is separate from the operator's pending review list, which comes from Study receipts.
4. **memory/stage · Stage** — Accept tutor submissions with state `pending` only. Require an assessed failure, matching skill, bounded trigger and guidance, and a passing comparison report in the protected report store. Recompute lesson_id over trial_id, skill, trigger, guidance and report_id in canonical JSON. Verify report linkage to the exact candidate and assessment, including any code digest. Refuse mismatches or unavailable evidence. Store immutable content and initial state.
5. **memory/review · Review** — Accept desk decisions `activate` or `reject` for pending items, `retire` for active or suspended items. Check exact report digest, current verdict and replay criteria again before activation. Reject stale or invalid transitions, including revoked evidence. Store decision and state atomically. Activating a lesson changes only text eligible for recall. Installing code, model adapters or permissions requires separate operator action outside this service.

## Invariants to test

Record and assess a failed lookup. Recall it, stage a passing report and verify zero guidance until review. Replay the decision, then retire it. The next retrieval must lose the guidance while keeping the trial. Repeat with a changed report, conflicting ID, different skill, database lock, lost response and power interruption before commit. No duplicate event, cross-skill leakage or partial activation is acceptable.
