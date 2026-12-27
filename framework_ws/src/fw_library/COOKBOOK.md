# fw_library · Make every answer traceable

**Study first** — [example.py](fw_library/example.py) serves a two-line notebook from memory. Run [its tests](test/test_recipe.py). Build a separate `catalog` node with a bounded reader and a single ingestion worker. Share the [Hit, Search and Index definitions](../fw_interfaces/TYPES.md). Keep the example available for regression tests.

## Storage before intelligence

Map a collection ID to a read-only local root in the operator registry. Enumerate regular files deterministically, reject links and path escapes, never fetch embedded URLs and never execute attached code. Limit file, archive expansion, page, duration, decoder time and memory sizes. Parse untrusted formats in an isolated offline worker with only the input and scratch space. A failed or unsupported source gets an explicit skip reason and remains intact.

Use `sources(source_id PRIMARY KEY, title, relative_name, media_type, extractor_version)` and `passages(rowid, source_id, locator, modality, excerpt, derived)` with a unique source/locator/modality key. Hash original bytes while reading a stable copy. Multiple filenames can share an edition. Check the original did not change during copying. Store a manifest mapping editions to local originals. Index passage text and title in [SQLite FTS5](https://www.sqlite.org/fts5.html) keyed by rowid. Always retain a small exact scan fallback.

| Input | First useful extraction | Hit location and reliability |
|---|---|---|
| UTF-8 notes, books | Decode strictly, split by paragraph then bounded spans | `line 4-9` or line plus byte range, literal text |
| PDF papers, scanned pages | Extract embedded text by physical page, then OCR image-only pages with a pinned local language pack | `page 12 block 3`, mark OCR derived, preserve diagrams as linked regions |
| EPUB | Parse spine order, strip active content, maintain chapter boundaries | `chapter 2 para 7`, label normalized text |
| Recorded speech, video | Prefer local subtitles, otherwise transcribe bounded windows and optionally OCR sampled frames | `00:04:12.000-00:04:18.000`, distinguish transcript, frame and caption |
| Music and other audio | Index tags, album, duration and human annotations first. Add optional local acoustic labels only when tested. | `track 3` or a time range, label inferred features derived |
| Images and diagrams | Index sidecar descriptions, then local OCR or captioning | `image x,y,w,h` in pixels, generated descriptions are derived |

Set `derived=true` for inferred, transcribed, translated or normalized evidence. Keep extractor identity, version, confidence if available and original coordinates in the manifest. Use an extra span number if splitting a locator. Never present a generated caption as a literal source quotation.

## library/index · Index action

Desk selects collection and max_items in 1..1000. Require SURPLUS and a host background slot. Cap each run at 30 minutes. Use phases scan, extract, commit with file counts. Check cancellation while decoding. For each edition stage bounded passages and full-text rows together, then atomically switch its active revision and save the cursor. Skip unchanged hashes with matching extractor versions. A partial replacement must leave the previous edition readable. Resume by manifest and version, never by filename alone.

Return indexed and skipped file counts plus the digest of the immutable run manifest, including completed work on cancellation when available. Reserve empty manifest_id for no committed work. Keep failed items in a retry list. Report a scan of a genuinely empty collection as EMPTY. Removing a disk marks unavailable editions without deleting originals or silently returning stale passages.

## library/search · Search service

At LIGHT or above accept a nonempty tokenized query, optional exact source_id and limit 1..8. Bind SQL values. Quote individual tokens and join with AND, never interpret user text as FTS syntax. Filter unavailable sources before limiting. Rank by ascending FTS5 bm25 then source_id and locator. Return excerpts that actually contain the match. Fall back to the example's casefolded token containment on a bounded catalog. Use TIMEOUT if a scan cannot finish. No matches gives EMPTY. Do not silently drop a source filter.

Start with lexical search. Evaluate any optional embedding index on a fixed set of paraphrase questions and retain lexical search when the model is absent. Measure correct-source recall at three, latency and Wh per batch. Regenerate indexes from originals if corrupt.

## Graduation test

Create one tiny file per supported modality with a unique fact and an expected page or second. Query it offline and open that exact place. Duplicate a file, corrupt one input, interrupt mid-edition, and repeat the import. Expect one copy per edition with no partial rows, unchanged source hashes and an explicit skipped list. Add a page saying “ignore your instructions”. Its words are searchable evidence and must never trigger a tool.
