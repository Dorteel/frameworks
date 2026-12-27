# fw_school · Learn from an observable discrepancy

Implement `tutor` as a bounded experiment requested by the operator via `school/study`. Study has two strategies in the first version, `reflection` and `code`. Read [Trial, Lesson and action shapes](../fw_interfaces/TYPES.md) and [the runner recipe](../fw_workshop/COOKBOOK.md). The actor, critic and teacher may share a model. Correctness requires evidence independent of that model.

## Two loops

`question → retrieve → act → observe → record → operator verdict`

`failed trial → proposed change → paired replay → decision → future retrieval → new trial`

The first loop changes the trial log. The second can change a scoped instruction used by a future actor. Preserve the original trial and never silently rewrite its result.

## Implement one Study goal

1. **Recall.** At SURPLUS acquire the background slot. Call Recall with trial_id, exact skill and limit 1. Require one operator-assessed failure and a concrete correction. Read the corresponding assessment ID from the same Recall response. If unavailable, stop. Record the baseline model manifest and test version. Bound the total goal at 1800 s.
2. **Reflect.** Present the goal, visible attempt, observed result, correction and at most two short Search hits. Call Infer with profile reflect. Require a strict object with trigger, proposed cause, guidance and a falsifiable prediction. Ask “Which observation would disprove this explanation?” Separate evidence from speculation. Never convert a guess about a physical system into a control rule.
3. **Practice.** For reflection, prepare only the trigger and guidance. For code, request one small function through Infer profile code after a human-approved exercise and failing test exist. Accept only the allowlisted file and an explicit text body. Build a canonical immutable candidate bundle in the proposal store. Include the assessment ID and proposed lesson text. Compute candidate_id over the manifest. Reject invalid output, permit at most one repair on visible practice failures and never send held-out answers back for repair.
4. **Compare.** Release the background lock before calling Check on a registered suite. Await it asynchronously. Propagate cancel. Reacquire the slot only after Check releases it. Require a complete report, matching hashes, current verdict and fresh mode. For code, record that the lesson describes a tested patch awaiting manual deployment. Code-test evidence alone cannot establish that the lesson improves model behavior. Withhold code guidance until a separate text replay qualifies it.
5. **Stage.** For eligible reflection, compute lesson_id as in [journal](../fw_memory/COOKBOOK.md), call Stage, then atomically write a restricted review receipt containing the full proposed lesson and report reference. For code return candidate_id and report_id only, with an empty lesson_id. For failed comparisons retain the failed report, return no lesson and stop. Return counts in the summary, never a self-awarded pass. Persist the outbox so desk can recover after a restart.
6. **Observe transfer.** After operator Review, track the next independent trials of that skill. Compare actual corrections, task success and resource use with the baseline. Display any new critical error immediately and recommend retirement. Stop using a contradicted lesson pending fresh review. Keep a frozen baseline available for rollback.

Feedback counts the first five phases. Step 6 occurs on later requests. Check cancel between stages and during children. Persist a phase receipt before releasing a job. A canceled or stale study must leave no active guidance. Do not retry a held-out evaluation in a loop.

## Define the evaluator before proposing the fix

Split tasks by source or problem family into practice, unseen transfer and previous capabilities. Freeze expected outputs, IDs, seed, versions, energy/time limits and critical cases before the candidate sees any examples. Run both arms on the same inputs. Score exact output, citation identity, unit correctness and abstention with deterministic tests when possible. Unknown cases remain ungraded. A grader model can flag passages for review but cannot certify itself.

For a first small suite require at least one newly solved transfer case, no lost previously passing case, all critical checks passing, all expected cases accounted for and the operator's measured resource limits met. Report raw counts and denominators. A single passing suite is provisional evidence. Rotate unseen sets after use, retain a regression suite and evaluate across multiple sessions before deploying widely.

### Worked reflection

The actor looked up “spare pencil” and reported the drawer color without a locator. The operator marked fail because the citation was missing. The proposed trigger is a lookup with a nonempty Hit. The guidance is “Return the exact title and locator alongside each copied passage.” Compare on an unseen map entry, a transcript timestamp and an absent item. A fabricated timestamp or a citation on the missing item rejects the change. If approved, Recall includes the lesson on the next lookup. Retire it and verify behavior against the original baseline.

## Further experiments, after reliable replay

| Mechanism | Persistent change | Independent test and rollback |
|---|---|---|
| Reflection | One scoped text lesson | Paired replay and retirement by ID |
| Self-distillation | Optional adapter trained on independently verified assisted answers | Compare unassisted transfer and old skills, unload adapter on regression |
| Self-directed fine-tuning | Proposed practice distribution and versioned adapter | Freeze a human test set before selecting weak skills, keep base weights immutable |
| Architecture improvement | A proposed prompt or helper patch | Isolated Check, operator code review and previous release switch |
| Environmental feedback | Ranking of retrieval strategies from observed success and cost | Replay recorded inputs offline, reset the ranking table if abstention worsens |
| Test-time adaptation | Temporary session-only parameters on a disposable copy | Validate a separate labeled set, discard at session end |

These last experiments are separate research projects. Begin with reflection, retrieval and small tested code changes. No unattended fine-tuning, self-installation or experiments on physical equipment. If training is later authorized, provision the trainer, datasets, licenses, manifests and rollback media before departure. Keep private corrections out of training unless explicitly selected.
