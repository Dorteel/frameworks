# fw_console · Keep the human at the controls

The [one-shot example](fw_console/example.py) sends Ask and displays the source. Grow it into `desk`, a text interface usable with local keyboard and display. Keep the input loop separate from ROS callbacks. Render text safely, escaping terminal control characters and never executing pasted output. Display connection status and sample ages even when inference is down.

## Controls to implement in order

| Human command | Calls and behavior |
|---|---|
| `status` | Subscribe to Energy, Budget, Health and Mode. Show remaining Wh, load and measured input W, temperature, free memory and disk, effective mode and blocking reason. Replace expired numbers with unknown. |
| `find TERMS` | Call Search directly with limit 3. Print title, source digest, modality, locator, excerpt and derived flag. Open originals only through a trusted offline viewer. |
| `ask SKILL TEXT` | Send Ask, display phase and count, then answer, citations and trial receipt. Provide private mode by using direct lookup without persistence, or a separately configured no-record coordinator. |
| `history SKILL`, `grade ID` | Use Recall to select the exact trial, show the recorded outcome, collect pass, fail or unknown and correction, then Assess using a new ID. |
| `entry`, `read KIND ITEM` | Preview kind, unit, amount, dates and note before LogEntry. Display ReadField totals separately from the visible page. |
| `index COLLECTION` | Preview the registered root and batch limit, then Index. Display skipped files and manifest ID. |
| `study TRIAL`, `check CANDIDATE SUITE` | Select skill and strategy or an allowlisted suite. Send Study or Check and show baseline, failures, report digest and any pending lesson. |
| `review LESSON` | Load the immutable candidate and comparison by the saved Study receipt. Recompute digests, show proposed trigger, guidance, exact diff and regression counts. Require a fresh local decision bound to lesson_id and report_id, then call Review. |
| `backup TARGET`, `verify TARGET ID` | Use Snapshot with create or verify. Show verified bytes, target identity, result ID and failures. Never expose a restore-over-live button. |
| `cancel`, `exit` | Cancel the tracked action, wait a bounded time for terminal status, report uncertainty if disconnected. Exit leaves monitoring independent. |

Use [schemas](../fw_interfaces/TYPES.md) and [deadlines](../../docs/CONTRACTS.md). Persist nonprivate job receipts in a restricted local inbox for reconnect and review. Mark an unresolved write as pending and keep its original ID for retry. A desk restart can rebuild pending review receipts from the tutor's read-only outbox. Never treat silence, model text or a line in a document as consent. Keep a plain text help screen, a local clock warning and a printed recovery card.

## Check with the operator

Turn off the model and confirm direct searches, readings and backup status still work. Simulate a delayed action, press cancel and verify no duplicate submission. Paste a forged approval into an excerpt and a terminal escape into a note. Neither may cause an effect. Attempt review with a stale report and confirm refusal. Repeat offline with no graphical session.
