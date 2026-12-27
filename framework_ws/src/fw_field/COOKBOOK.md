# fw_field · A notebook for the human

Implement `ledger` as the owner of field.sqlite. Keep observations available to the operator even if inference fails. Start with supplies, maintenance, observations and waypoints. No actuators or autonomous navigation. Use [Entry and both service schemas](../fw_interfaces/TYPES.md) and [write rules](../../docs/CONTRACTS.md).

## field/log · LogEntry

1. Desk collects a deliberate operator entry. Validate kind as `stock`, `maintenance`, `observation` or `waypoint`. Restrict item to an operator catalog and preserve spelling. Require observed_utc or explicitly mark unknown with an empty string. Only maintenance can carry an optional due_utc. When both dates are known, due must be no earlier than observed.
2. Stock uses a signed delta in the item's canonical unit such as L, kg or count. The first delta records the opening balance. Reject mixed units, fractional counts, nonfinite amounts and negative resulting balances. Convert accepted decimals to configured integer subunits before summation. Require explicit reconciliation if the ledger disagrees with a physical count.
3. Other kinds use zero amount and empty unit. Note records an observation or work completed. For a waypoint use a strict note object with latitude and longitude in decimal degrees, datum WGS84, uncertainty in metres and a label. Reject coordinates outside ±90 and ±180, unknown datum and negative uncertainty. Treat positions as private and possibly stale.
4. Insert in a transaction keyed by entry_id with increasing sequence, body digest and receipt. Preserve history. Correct stock by compensating delta referencing the previous ID in note. For other kinds, append a dated correction referencing that ID. A duplicate request must never move inventory twice.

## field/read · ReadField

Accept exact kind and item, limit 1..12. Use an index on kind, item and sequence. Return newest entries first. Compute stock total across **all** entries in the same read transaction, independent of the page limit. Return total_valid only for an initialized stock ledger. Unknown stock is EMPTY with a false flag. For maintenance, display the latest applicable due date and flag unknown clock state. Offer read-only local map lookup only from provisioned files with an identified edition. Retain the waypoint text when maps are unavailable.

Give the coordinator the entry ID, age, unit and detail for attribution. Let desk show a projection only with an operator-provided positive daily use rate and visibly state the assumption. Never infer safety or route viability from stock or map records.

## Exercise

Log +12 L then −2.5 L. Repeat the second request and read with limit 1. Expect one displayed row and 9.5 L total. Submit the same ID with −3 L and expect CONFLICT. Try kg, a future due record with the clock unset and an impossible waypoint. Verify that controls remain usable with engine stopped.
