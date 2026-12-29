# Interface reference

Every definition below is a verbatim copy of its adjacent source file. Edit the source and this page together. Read [wire rules](../../docs/CONTRACTS.md) for shared conventions and the [graph](../../docs/GRAPH.md) for endpoint owners and package recipes. Each recipe specifies validation, algorithms and failure tests.

## [msg/Energy.msg](msg/Energy.msg)

One coherent station reading. Wh is remaining usable energy before the software reserve.

```text
uint64 boot_ms
bool valid
float64 remaining_wh
float64 load_w
float64 solar_w
float64 wind_w
string<=96 source
```

## [msg/Budget.msg](msg/Budget.msg)

Station constraint on compute. Headroom is in Wh. Never use as a charger command.

```text
uint64 boot_ms
uint8 STOP=0
uint8 LIGHT=1
uint8 NORMAL=2
uint8 SURPLUS=3
uint8 level
float64 headroom_wh
string<=128 reason
```

## [msg/Health.msg](msg/Health.msg)

Resource snapshot of this workstation. Bytes refer to the state volume and host memory.

```text
uint64 boot_ms
bool valid
uint64 disk_free_bytes
uint64 ram_available_bytes
float32 temperature_c
string<=128 reason
```

## [msg/Mode.msg](msg/Mode.msg)

Effective workload ceiling combining station and workstation limits.

```text
uint64 boot_ms
uint8 level
string<=128 reason
```

## [msg/Hit.msg](msg/Hit.msg)

A bounded extract with a stable location in one edition of a source.

```text
string<=64 source_id
string<=160 title
string<=24 modality
string<=96 locator
string<=1024 excerpt
bool derived
```

## [msg/Trial.msg](msg/Trial.msg)

One observed attempt and the evidence available to its evaluator.

```text
string<=64 trial_id
string<=64 task_id
string<=64 skill
string<=1024 goal
string<=2048 attempt
string<=1024 observation
string<=64 evidence_id
string<=64 version_id
```

## [msg/Lesson.msg](msg/Lesson.msg)

A scoped hypothesis that can later be replayed, activated or retired.

```text
string<=64 lesson_id
string<=64 trial_id
string<=64 skill
string<=512 trigger
string<=1024 guidance
string<=64 report_id
string<=16 state
```

## [msg/Entry.msg](msg/Entry.msg)

A single operator observation, stock delta, waypoint or reminder.

```text
string<=64 entry_id
string<=24 kind
string<=80 item
string<=32 unit
float64 amount
string<=32 observed_utc
string<=32 due_utc
string<=512 note
```

## [srv/Search.srv](srv/Search.srv)

Look up a few passages or one specific edition without launching inference.

```text
string<=256 query
string<=64 source_id
uint8 limit
---
string<=24 code
Hit[<=8] hits
```

## [srv/Record.srv](srv/Record.srv)

Append one immutable attempt and bind later feedback to its ID.

```text
Trial trial
---
string<=24 code
```

## [srv/Assess.srv](srv/Assess.srv)

Attach an external verdict to a recorded attempt.

```text
string<=64 assessment_id
string<=64 trial_id
string<=16 verdict
string<=512 correction
---
string<=24 code
```

## [srv/Recall.srv](srv/Recall.srv)

Select prior attempts, verdicts and active guidance by skill, optionally by ID.

```text
string<=64 skill
string<=64 trial_id
uint8 limit
---
string<=24 code
Trial[<=4] trials
string<=64[<=4] assessment_ids
string<=16[<=4] verdicts
string<=512[<=4] corrections
Lesson[<=4] lessons
```

## [srv/Stage.srv](srv/Stage.srv)

Store a proposed lesson alongside its originating trial and evaluation.

```text
Lesson lesson
---
string<=24 code
```

## [srv/Review.srv](srv/Review.srv)

Apply an operator decision to the exact candidate and report displayed.

```text
string<=64 decision_id
string<=64 lesson_id
string<=64 report_id
string<=16 decision
---
string<=24 code
```

## [srv/LogEntry.srv](srv/LogEntry.srv)

Persist an explicit human entry, including corrections as new rows.

```text
Entry entry
---
string<=24 code
```

## [srv/ReadField.srv](srv/ReadField.srv)

Fetch current stock or recent records for one item.

```text
string<=24 kind
string<=80 item
uint8 limit
---
string<=24 code
Entry[<=12] entries
bool total_valid
float64 total_amount
string<=32 unit
```

## [action/Ask.action](action/Ask.action)

Handle a single human task with evidence, an answer or an explicit abstention.

```text
string<=64 job_id
string<=1024 question
string<=64 skill
uint32 max_seconds
---
string<=24 code
string<=4096 answer
Hit[<=8] citations
string<=64 trial_id
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Infer.action](action/Infer.action)

Generate bounded text with one local model profile.

```text
string<=64 job_id
string<=32 profile
string<=16384 prompt
uint32 max_tokens
uint32 max_seconds
---
string<=24 code
string<=4096 text
string<=64 version_id
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Index.action](action/Index.action)

Resume ingestion of one operator-selected collection.

```text
string<=64 job_id
string<=64 collection_id
uint32 max_items
---
string<=24 code
uint32 indexed
uint32 skipped
string<=64 manifest_id
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Check.action](action/Check.action)

Run a named test suite on a content-addressed candidate.

```text
string<=64 job_id
string<=64 candidate_id
string<=64 suite_id
uint32 max_seconds
---
string<=24 code
string<=64 report_id
uint32 passed
uint32 failed
string<=1024 summary
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Study.action](action/Study.action)

Evaluate one failed trial and prepare a reviewable intervention.

```text
string<=64 job_id
string<=64 trial_id
string<=64 skill
string<=24 strategy
uint32 max_seconds
---
string<=24 code
string<=64 lesson_id
string<=64 candidate_id
string<=64 report_id
string<=1024 summary
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Snapshot.action](action/Snapshot.action)

Create or verify an offline recovery set without overwriting live state.

```text
string<=64 job_id
string<=16 operation
string<=64 target_id
string<=64 snapshot_id
---
string<=24 code
string<=64 result_id
uint64 verified_bytes
string<=256 detail
---
string<=48 phase
uint32 completed
uint32 total
```

## [action/Listen.action](action/Listen.action)

```text
uint32 max_seconds
---
string<=24 code
string<=1024 text
---
string<=48 phase
```

## [action/Speak.action](action/Speak.action)

```text
string<=4096 text
uint32 max_seconds
---
string<=24 code
---
string<=48 phase
```
