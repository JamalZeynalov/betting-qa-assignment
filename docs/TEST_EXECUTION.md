<a id="top"></a>

# Test Execution Results and Bug Reports

| Item | Value |
|---|---|
| Run date | 2026-12-01 |
| Application | https://qae-assignment-tau.vercel.app, version 1.0.0 (footer) |
| API | Sports Betting API 1.0.0 (`/api/docs`) |
| Browser | Google Chrome 158.0.8127.37 (desktop, macOS) |

In API examples `<user-id>` stands for the candidate user id.

## Executed scenarios (top 3)

| Scenario | Result | Bugs |
|---|---|---|
| TC-01 Single bet on an upcoming match is placed and the receipt matches the bet slip | Failed | [BUG-04](#bug-04), [BUG-05](#bug-05), [BUG-06](#bug-06), [BUG-07](#bug-07) |
| TC-02 Bet on a past match is rejected | Failed | [BUG-02](#bug-02), [BUG-03](#bug-03) |
| TC-03 Stake exceeding the available balance is rejected | Failed (UI passed, API failed) | [BUG-01](#bug-01) |

Notes:
- TC-01: the bet is placed and €1.00 is deducted on the backend. The bet slip, the "Placing..." state,
  Bet ID, timestamp and clearing the selection after closing the receipt work as expected.
- TC-03: the UI shows "Insufficient balance" and disables "Place Bet"; the API accepts the same bet.

## Bugs found during scenario execution

| ID | Title | Severity | Scenario |
|---|---|---|---|
| [BUG-01](#bug-01) | API accepts a stake above the balance, the balance becomes negative | Critical | TC-03 |
| [BUG-02](#bug-02) | Bets on past matches are accepted | Critical | TC-02 |
| [BUG-03](#bug-03) | Match list API returns past matches | Medium | TC-02 |
| [BUG-04](#bug-04) | Receipt shows the stake doubled as the potential payout, the odds are ignored | Low | TC-01 |
| [BUG-05](#bug-05) | Receipt shows home and away teams in reversed order | Low | TC-01 |
| [BUG-06](#bug-06) | Receipt does not show the selection | Low | TC-01 |
| [BUG-07](#bug-07) | Balance in the UI is not updated after a bet is placed | Low | TC-01 |

## Bugs found during exploratory testing

| ID | Title | Severity | Related scenario |
|---|---|---|---|
| [BUG-08](#bug-08) | Repeated clicks on "Place Bet" place several bets and charge for each | Critical | TC-04 |
| [BUG-09](#bug-09) | Negative stake is accepted and increases the balance | Critical | TC-05 |
| [BUG-10](#bug-10) | API truncates the payout instead of rounding it | Low | TC-05 |
| [BUG-11](#bug-11) | Kickoff time is not shown, only the date | Low | — |
| [BUG-12](#bug-12) | Malformed JSON returns 500 instead of 400 | Low | — |
| [BUG-13](#bug-13) | GET on the place bet endpoint returns 200 instead of 405 | Low | — |
| [BUG-14](#bug-14) | Odds filter accepts an invalid range without feedback | Low | — |
| [BUG-15](#bug-15) | Odds filter excludes the boundary values | Low | — |
| [BUG-16](#bug-16) | Match counter is not updated after filtering | Low | — |
| [BUG-17](#bug-17) | Reset balance sets €120.00 instead of the initial €125.50 | Low | — |
| [BUG-18](#bug-18) | Place bet response returns currency "USD" | Low | — |
| [BUG-19](#bug-19) | Bet slip does not show the available balance while a selection is active | Low | — |

---

<a id="bug-01"></a>

### BUG-01 — API accepts a stake above the balance, the balance becomes negative

- **Severity:** Critical

**Reproduction Steps**
1. Make the balance lower than €100.00 (here: €99.50).
2. Place a bet with a stake equal to the balance + €0.01:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" \
     -d '{"matchId": "premier-league-manutd-newcastle-2026-12-04", "selection": "HOME", "stake": 99.51}'
   ```
3. Get the balance:
   ```bash
   curl -s "https://qae-assignment-tau.vercel.app/api/balance" -H "x-user-id: <user-id>"
   ```

**Expected Result:** the bet is rejected with an insufficient balance error; the balance stays €99.50.

**Actual Result:** the bet is accepted, and the response itself already returns a negative balance:
```json
{"message": "Bet placed successfully", "matchId": "premier-league-manutd-newcastle-2026-12-04",
 "selection": "HOME", "stake": 99.51, "odds": 2.05, "payout": 203.99, "balance": -0.01, "currency": "USD"}
```
`GET /api/balance` confirms it: `{"balance": -0.01, "currency": "EUR"}`.
The UI blocks the same stake ("Insufficient balance", "Place Bet" disabled), so only the backend check is missing.

**Business Impact:** Users can bet money they do not have.

**Evidence:** API responses above; UI for the same stake: ![TC-03](screenshots/TC-03_ui_stake_over_balance.png)

[Back to top](#top)

---

<a id="bug-02"></a>

### BUG-02 — Bets on past matches are accepted

- **Severity:** Critical

**Reproduction Steps**
1. Open the app. Find a match labeled "PAST", e.g. Manchester Utd vs Chelsea (Fri, Feb 27).
2. Click "1", enter stake `1.00`, click "Place Bet".
3. The same via API:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" \
     -d '{"matchId": "premier-league-manutd-chelsea", "selection": "HOME", "stake": 10}'
   ```

**Expected Result:** a bet on a past match is rejected; the balance is unchanged.

**Actual Result:**
- UI: the odds of the past match are active; the bet is placed ("Bet Placed Successfully!"), the balance goes from €119.00 to €118.00.
- API: balance before `124.5`, response `200`:
  ```json
  {"message": "Bet placed successfully", "matchId": "premier-league-manutd-chelsea", "selection": "HOME",
   "stake": 10, "odds": 2.45, "payout": 24.5, "balance": 114.5, "currency": "USD"}
  ```

**Business Impact:** Users can cheat the system by betting on matches with a known result.

**Evidence:** ![past match](screenshots/TC-02_past_match_card.png) ![receipt](screenshots/TC-02_receipt.png)

[Back to top](#top)

---

<a id="bug-03"></a>

### BUG-03 — Match list API returns past matches

- **Severity:** Medium

**Reproduction Steps**
1. Get the matches:
   ```bash
   curl -s "https://qae-assignment-tau.vercel.app/api/matches" -H "x-user-id: <user-id>"
   ```
2. Compare `kickoffDate` with today (2026-12-01).
3. Open the app and check the "Upcoming Football Matches" list.

**Expected Result:** only upcoming matches are returned and listed.

**Actual Result:** 103 matches are returned: 94 with `kickoffDate` before today, 1 today, 8 upcoming. Example:
```json
{"id": "premier-league-manutd-chelsea", "competition": "Premier League", "kickoffDate": "2026-02-27",
 "homeTeam": "Manchester Utd", "awayTeam": "Chelsea", "odds": {"home": 2.45, "draw": 3.1, "away": 2.8}}
```
The UI shows them under "Upcoming Football Matches" with a "PAST" label and active odds.
The match list is the source for BUG-02: the user is offered matches that should not be available for betting.

**Business Impact:** Users have to scroll through finished matches to find the ones they can bet on.

**Evidence:** ![match list](screenshots/TC-02_past_match_card.png)

[Back to top](#top)

---

<a id="bug-04"></a>

### BUG-04 — Receipt shows the stake doubled as the potential payout, the odds are ignored

- **Severity:** Low

**Reproduction Steps**
1. Select "1" on Manchester Utd vs Newcastle (odds 2.05), enter stake `1.00`.
2. Check "Potential Payout" in the bet slip, click "Place Bet", check the receipt.

**Expected Result:** the receipt shows potential payout €2.05 (stake × odds), the same as the bet slip.

**Actual Result:** the bet slip shows €2.05, the receipt shows €2.00. The receipt always shows stake × 2,
the odds are not used: stake €1.00 gives €2.00 for odds 2.05, 2.45 and 3.30.
The bet slip and the API use the odds (e.g. API: stake 10, odds 2.45 → `"payout": 24.5`).

**Business Impact:** Users are confused by incorrect numbers, even though the real payout is correct.

**Evidence:** ![bet slip](screenshots/TC-01_bet_slip.png) ![receipt](screenshots/TC-01_receipt.png)

[Back to top](#top)

---

<a id="bug-05"></a>

### BUG-05 — Receipt shows home and away teams in reversed order

- **Severity:** Low

**Reproduction Steps**
1. Place a bet on Manchester Utd vs Newcastle (Manchester Utd is home in the list and `"homeTeam"` in the API).
2. Check "Match" in the receipt.

**Expected Result:** "Manchester Utd vs Newcastle" (home team first, as in the list).

**Actual Result:** "Newcastle vs Manchester Utd". Reproduced on every bet.

**Business Impact:** Users may think the bet was placed on the other team.

**Evidence:** ![receipt](screenshots/TC-01_receipt.png)

[Back to top](#top)

---

<a id="bug-06"></a>

### BUG-06 — Receipt does not show the selection

- **Severity:** Low

**Reproduction Steps**
1. Place any bet.
2. Check the receipt fields.

**Expected Result:** the receipt shows Bet ID, match, selection, stake, odds at placement, potential payout and placement timestamp.

**Actual Result:** there is no selection (Home / Draw / Away) in the receipt.

**Business Impact:** Users cannot confirm which outcome they bet on.

**Evidence:** ![receipt](screenshots/TC-01_receipt.png)

[Back to top](#top)

---

<a id="bug-07"></a>

### BUG-07 — Balance in the UI is not updated after a bet is placed

- **Severity:** Low

**Reproduction Steps**
1. Note the balance in the header (€120.00).
2. Place a bet with stake `1.00` and close the receipt.
3. Compare the header and bet slip balance with the API:
   ```bash
   curl -s "https://qae-assignment-tau.vercel.app/api/balance" -H "x-user-id: <user-id>"
   ```

**Expected Result:** the header and the bet slip show €119.00.

**Actual Result:** the header and the bet slip still show €120.00; the API returns `{"balance": 119, "currency": "EUR"}`.
The correct value appears only after a page reload.

**Business Impact:** Users see more money than they have and get rejected when they try to bet it.

**Evidence:**

Before the bet (€1.00 selected, balance €120.00):

![before](screenshots/BUG-07_1_before_bet.png)

After the bet and closing the receipt (header and bet slip still €120.00, `GET /api/balance` returns `119`):

![after](screenshots/BUG-07_2_after_bet.png)

[Back to top](#top)

---

<a id="bug-08"></a>

### BUG-08 — Repeated clicks on "Place Bet" place several bets and charge for each

- **Severity:** Critical

**Reproduction Steps**
1. Select an upcoming match, enter stake `1.00`.
2. Click "Place Bet" several times quickly (or double click).
3. Close the receipts one by one.
4. Check the balance:
   ```bash
   curl -s "https://qae-assignment-tau.vercel.app/api/balance" -H "x-user-id: <user-id>"
   ```

**Expected Result:** "Place Bet" is disabled after the first click; one bet is placed; €1.00 is deducted once.

**Actual Result:**
- Every click sends its own `POST /api/place-bet`; the button is not disabled after the first click.
- Every accepted request opens its own "Bet Placed Successfully!" receipt. The receipts look the same
  (only the Bet ID differs), so the user closes the same window several times.
- Every accepted request deducts the stake: a double click with stake €1.00 moved the balance from €120.00 to €118.00.
  The header does not show it (BUG-07), so the user does not notice the double charge.
- The result depends on the interval between clicks: requests that overlap in time get `409`
  ("bet already in progress"), the UI ignores it silently; the others are accepted (`200` + `200`).
  In about 5 manual attempts both outcomes happened.

**Business Impact:** Users are charged twice for one bet and ask for refunds.

**Evidence:** API balance before `120`, after one double click with stake 1.00: `118`.

[Back to top](#top)

---

<a id="bug-09"></a>

### BUG-09 — Negative stake is accepted and increases the balance

- **Severity:** Critical

**Reproduction Steps**
1. Get the balance (here: `114`).
2. Place a bet with a negative stake:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" \
     -d '{"matchId": "premier-league-manutd-newcastle-2026-12-04", "selection": "HOME", "stake": -10}'
   ```
3. Get the balance again.

**Expected Result:** rejected with the minimum stake error (stake must be positive); the balance is unchanged.

**Actual Result:**
```json
{"message": "Bet placed successfully", "matchId": "premier-league-manutd-newcastle-2026-12-04",
 "selection": "HOME", "stake": -10, "odds": 2.05, "payout": -20.5, "balance": 124, "currency": "USD"}
```
The balance goes from `114` to `124`. Stake `0` is rejected (`422 invalid_stake_min`), so only negative values pass.
The UI input does not allow a minus sign, so the request has to be sent directly.

**Business Impact:** Users can add money to their balance without limit.

**Evidence:** API response above.

[Back to top](#top)

---

<a id="bug-10"></a>

### BUG-10 — API truncates the payout instead of rounding it

- **Severity:** Low

**Reproduction Steps**
1. Place a bet with stake `1` on a selection with odds 2.05:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" \
     -d '{"matchId": "premier-league-manutd-newcastle-2026-12-04", "selection": "HOME", "stake": 1}'
   ```
2. Compare `payout` with stake × odds and with "Potential Payout" in the bet slip for the same stake.

**Expected Result:** payout = 1 × 2.05 = 2.05, the same as in the bet slip.

**Actual Result:** `"payout": 2.04` (the bet slip shows €2.05). Same for stake 99.51 at odds 2.05:
the API returns `203.99`, the bet slip shows €204.00 (exact value 203.9955). Other values are correct
(stake 1 at odds 3.45 → `3.45`, stake 10 at odds 2.45 → `24.5`), so the payout looks truncated after a floating point multiplication.
Note: the request in step 1 also contained extra fields (`"odds": 1000, "payout": 99999, "balance": 99999`);
they were ignored (`"odds": 2.05`, balance decreased by 1).

**Business Impact:** Reports based on the API show payouts €0.01 lower than expected.

**Evidence:** API responses above; bet slip: ![bet slip](screenshots/TC-01_bet_slip.png)

[Back to top](#top)

---

<a id="bug-11"></a>

### BUG-11 — Kickoff time is not shown, only the date

- **Severity:** Low

**Reproduction Steps**
1. Open the app and check the match labels.
2. Get the matches:
   ```bash
   curl -s "https://qae-assignment-tau.vercel.app/api/matches" -H "x-user-id: <user-id>"
   ```

**Expected Result:** each match shows a kickoff date/time label.

**Actual Result:** the UI shows only a date ("Fri, Feb 27", "Friday", "Today"). The API returns only
`"kickoffDate": "2026-12-04"` (`YYYY-MM-DD`), there is no kickoff time.

**Business Impact:** Users cannot plan their bets around kickoff.

**Evidence:** ![match list](screenshots/TC-02_past_match_card.png)

[Back to top](#top)

---

<a id="bug-12"></a>

### BUG-12 — Malformed JSON returns 500 instead of 400

- **Severity:** Low

**Reproduction Steps**
1. Send a request with a broken JSON body:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" -d '{bad json'
   ```

**Expected Result:** the malformed payload is rejected with `400`.

**Actual Result:** `500 {"error": "internal_server_error", "message": "Unable to process request."}`.
A JSON array (`[]`) and an empty body are handled correctly: `400 invalid_request`.

**Business Impact:** Client errors look like server outages and trigger false alerts.

**Evidence:** API response above.

[Back to top](#top)

---

<a id="bug-13"></a>

### BUG-13 — GET on the place bet endpoint returns 200 instead of 405

- **Severity:** Low

**Reproduction Steps**
1. Send an unsupported method:
   ```bash
   curl -s -i "https://qae-assignment-tau.vercel.app/api/place-bet" -H "x-user-id: <user-id>"
   ```

**Expected Result:** `405 {"error": "method_not_allowed"}`, as for `POST /api/matches` and `DELETE /api/balance`.

**Actual Result:** `200 {}`.

**Business Impact:** Wrong API calls look successful, so integration bugs stay hidden.

**Evidence:** API response above.

[Back to top](#top)

---

<a id="bug-14"></a>

### BUG-14 — Odds filter accepts an invalid range without feedback

- **Severity:** Low

**Reproduction Steps**
1. Open "Odds" filter.
2. Enter MIN `5`, MAX `2`, click "Apply".

**Expected Result:** the invalid range is rejected with clear feedback.

**Actual Result:** the range is applied without any message; the filter shows "Odds: 5.00 - 2.00" and the list becomes empty.

**Business Impact:** Users see an empty list and may think there are no matches.

**Evidence:** ![input](screenshots/BUG_odds_filter_min_gt_max_input.png) ![result](screenshots/BUG_odds_filter_min_gt_max.png)

[Back to top](#top)

---

<a id="bug-15"></a>

### BUG-15 — Odds filter excludes the boundary values

- **Severity:** Low

**Reproduction Steps**
1. Open "Odds" filter, enter MIN `2.05`, MAX `2.05`, click "Apply".
2. Open "Odds" filter, enter MIN `2`, MAX `3`, click "Apply".

**Expected Result:** the range is inclusive: matches with odds equal to MIN or MAX are shown.

**Actual Result:**
- 2.05 - 2.05: no matches, while 10 matches in `GET /api/matches` have odds 2.05.
- 2.00 - 3.00: 69 matches; 4 matches with odds exactly 2.00 are hidden (e.g. Napoli, Monaco, Celtic, Newcastle as home: `"home": 2`).

**Business Impact:** Users miss matches that fit the chosen odds.

**Evidence:** ![result](screenshots/BUG_odds_filter_inclusive.png)

[Back to top](#top)

---

<a id="bug-16"></a>

### BUG-16 — Match counter is not updated after filtering

- **Severity:** Low

**Reproduction Steps**
1. Apply any date or odds filter, e.g. Odds `2.05 - 2.05` (empty result) or Date `04/12/2026 — 10/12/2026` (3 matches).
2. Check the counter next to the list title.

**Expected Result:** the counter shows the number of displayed matches.

**Actual Result:** the counter always shows "Showing 103 matches".

**Business Impact:** Users cannot see how many matches fit the filter.

**Evidence:** ![result](screenshots/BUG_odds_filter_inclusive.png)

[Back to top](#top)

---

<a id="bug-17"></a>

### BUG-17 — Reset balance sets €120.00 instead of the initial €125.50

- **Severity:** Low

**Reproduction Steps**
1. Reset the balance and get it right after:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/reset-balance" -H "x-user-id: <user-id>"
   curl -s "https://qae-assignment-tau.vercel.app/api/balance" -H "x-user-id: <user-id>"
   ```

**Expected Result:** the balance is reset to the initial €125.50, and the response body and the persisted balance are the same.

**Actual Result:**
```json
{"message": "Balance reset successfully", "balance": 125.5, "currency": "EUR"}
{"balance": 120, "currency": "EUR"}
```
The response reports the initial value, but the persisted balance is €120.00: `GET /api/balance`,
the header in the UI and the next bets all use 120. Reproduced on every reset. Found while preparing test data.
Swagger describes this response as "response payload may differ from persisted balance",
which contradicts the spec ("Response body and persisted state must be consistent after reset").

**Business Impact:** After a reset the user has €5.50 less than the initial balance,
and tests that trust the response start from a wrong balance.

**Evidence:** API responses above.

[Back to top](#top)

---

<a id="bug-18"></a>

### BUG-18 — Place bet response returns currency "USD"

- **Severity:** Low

**Reproduction Steps**
1. Place any valid bet via API and get the balance:
   ```bash
   curl -s -X POST "https://qae-assignment-tau.vercel.app/api/place-bet" \
     -H "x-user-id: <user-id>" -H "Content-Type: application/json" \
     -d '{"matchId": "premier-league-manutd-newcastle-2026-12-04", "selection": "HOME", "stake": 1}'
   curl -s "https://qae-assignment-tau.vercel.app/api/balance" -H "x-user-id: <user-id>"
   ```

**Expected Result:** `"currency": "EUR"` in both responses.

**Actual Result:** `POST /api/place-bet` returns `"currency": "USD"`; `GET /api/balance` returns `"currency": "EUR"`.
The amounts are the same, only the label is wrong.

**Business Impact:** Amounts may be shown or converted in the wrong currency.

**Evidence:** response in BUG-01.

[Back to top](#top)

---

<a id="bug-19"></a>

### BUG-19 — Bet slip does not show the available balance while a selection is active

- **Severity:** Low

**Reproduction Steps**
1. Check the bet slip header without a selection: "Balance: €120.00".
2. Click any odds button.

**Expected Result:** the bet slip shows the entered stake, the available balance and the potential payout.

**Actual Result:** while a selection is active, the balance in the bet slip header is replaced by "Remove All";
the balance is visible only in the page header.

**Business Impact:** Users have to check the page header to see how much they can bet.

**Evidence:** ![bet slip](screenshots/TC-03_ui_stake_over_balance.png)

[Back to top](#top)
