# Strategy and Recommendations

## Why these 2 tests were automated
<!-- TODO -->

## What is intentionally left manual
<!-- TODO -->

## Recommendations for scaling
1. TODO

<!-- DRAFT NOTES (Jamal, 2026-12-01), automated tests:
UI: happy path (single bet on an upcoming match, soft checks of the receipt and balance).
API: "Place bet API rejects stakes that are not allowed", parametrized:
  negative (-10), zero (0), below_minimum (0.99), above_maximum (100.01), too_many_decimals (1.001)
  -> 422 + error code + balance unchanged.
Why: business rule check (validation) the UI test cannot cover, because the UI blocks these values;
no overlap with the UI happy path; no money spent when the backend is correct; catalog independent;
catches BUG-09 (negative stake). Not chosen: past match (no past matches after the fix),
stake > balance (needs a real bet to set up), double click (UI defect, flaky on API).
-->

<!-- DRAFT NOTES (Jamal, 2026-12-01), to be shaped into recommendations:

Duplicate bet protection on the backend (TC-04).
POST /api/place-bet is a plain "create" with no client request id, so any client
(web UI today, an MCP server or a betting terminal tomorrow) can create the same bet twice.
The UI fix (disable the button after the first click) protects only the web UI.
Options:
- Idempotency key: the client sends an "Idempotency-Key" header (UUID per bet attempt);
  the server returns the original result for a repeated key instead of creating a new bet.
  Covers double clicks, network retries and "Rebet" after a lost response.
- Duplicate window: the server rejects a bet with the same user + match + selection + stake
  within a short window (e.g. 30 s) with a "duplicate_bet" error, unless the client
  explicitly confirms it (e.g. "confirmDuplicate": true). Pre-match only, so a short wait
  does not hurt the user. Confirmation is better than a hard block: a user may really want a second bet.
-->

