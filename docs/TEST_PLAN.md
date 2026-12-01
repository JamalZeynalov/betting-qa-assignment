# Test Plan — Single Bet Placement

## Priorities
- **Critical** — the core flow, or money loss.
- **High** — money impact that needs a deliberately crafted request.

## Preconditions
- The app is opened as `https://qae-assignment-tau.vercel.app/?user-id=<user-id>`.

## Scope

### In scope
Single bet placement on football matches, stake and balance rules, bet receipt, request validation.

### Out of scope
- Excluded by the spec: live betting, multi-bets, other sports, mobile UX.
- Consciously omitted from this plan: stake precision, user context validation (`x-user-id`),
  unknown match / invalid selection, selection replacement, error modal, filters, currency label.

## Scenarios

| ID | Title | Priority | Type |
|---|---|---|---|
| TC-01 | Single bet on an upcoming match is placed and the receipt matches the bet slip | Critical | Happy path |
| TC-02 | Bet on a past match is rejected | Critical | Negative (business rule) |
| TC-03 | Stake exceeding the available balance is rejected | Critical | Negative (validation) |
| TC-04 | Repeated clicks on "Place Bet" place only one bet | Critical | Negative (user behavior) |
| TC-05 | Place-bet request with tampered or extra fields cannot affect money | High | Negative (validation) |
| TC-06 | Stake limits are enforced at the boundaries | High | Boundary |

Top 3 for execution: TC-01, TC-02, TC-03.

---

### TC-01 — Single bet on an upcoming match is placed and the receipt matches the bet slip

- **Priority:** Critical
- **Risk Rationale:** The core business flow: if bet placement breaks, the platform earns nothing.
  Wrong numbers in the bet slip or the receipt also cost user trust.

**Steps**
1. Note the balance in the header.
2. Find an upcoming match and click the "1" (home win) odds button.
3. In the bet slip, enter stake `1.00`.
4. Check the potential payout in the bet slip.
5. Click "Place Bet".
6. Check the receipt, then close it.

**Expected Result**
- The bet slip shows one active selection (match, selection, odds), the entered stake,
  the available balance and the potential payout = stake × odds (including the stake).
- The button enters the loading state ("Placing...") and the flow resolves to one final outcome:
  the success receipt.
- The receipt shows: Bet ID, match as "home vs away", selection, stake €1.00, odds at placement,
  potential payout = stake × odds, placement timestamp. All values equal what was shown before placement.
- The balance in the header and in the bet slip is decreased by €1.00.
- After closing the receipt there is no active selection.

---

### TC-02 — Bet on a past match is rejected

- **Priority:** Critical
- **Risk Rationale:** A bet on a match with a known result (past-posting) is a direct loss
  for the platform and an open door to fraud.

**Steps**
1. Find a match with a kickoff date in the past.
2. Try to select its odds and place a bet with stake `1.00`.

**Expected Result**
- Only upcoming matches are displayed; a past match cannot be selected.
- If the request is sent anyway, it is rejected; no bet is created and no receipt is shown.
- The balance is unchanged.

---

### TC-03 — Stake exceeding the available balance is rejected

- **Priority:** Critical
- **Risk Rationale:** A stake above the balance is a bet on credit: the platform may pay out
  winnings on money the user never had.

**Preconditions**
- Runs separately from other scenarios, in one thread.
- The balance is reset (`POST /api/reset-balance`) before each run.

**Steps**
1. If the balance is €100.00 or more, place a valid bet that brings it below €100.00.
2. Select an upcoming match.
3. Enter a stake equal to the current balance + €0.01.
4. Try to place the bet.

**Expected Result**
- The UI shows "Insufficient balance" and placement is blocked.
- The API rejects the same request with an insufficient balance error.
- The balance is unchanged.

---

### TC-04 — Repeated clicks on "Place Bet" place only one bet

- **Priority:** Critical
- **Risk Rationale:** One accidental double click charges the customer twice for one bet,
  which leads to complaints and refunds.

**Steps**
1. Select an upcoming match and enter stake `1.00`.
2. Quickly click "Place Bet" several times.
3. Check the number of bets and the balance.

**Expected Result**
- After the first click the button is disabled until the final outcome.
- Exactly one bet is placed and one success receipt is shown;
  a duplicate request sent while the first one is in progress is rejected (409).
- The balance is decreased by €1.00 once.

---

### TC-05 — Place-bet request with tampered or extra fields cannot affect money

- **Priority:** High
- **Risk Rationale:** If the backend trusts client data, a crafted request sets its own odds or payout,
  or a negative stake increases the balance.

**Steps**
1. Send `POST /api/place-bet` for an upcoming match with a valid stake `1.00`
   and extra fields `"odds": 1000`, `"payout": 99999`, `"balance": 99999`.
2. Send `POST /api/place-bet` with stake `-10`.

**Expected Result**
- Step 1: the bet is placed; the response returns the catalog odds of the selection
  and payout = 1.00 × catalog odds; the extra fields are ignored; the balance is decreased by €1.00 only.
- Step 2: rejected with the minimum stake error (stake must be positive);
  no bet is created; the balance is unchanged.

---

### TC-06 — Stake limits are enforced at the boundaries

- **Priority:** High
- **Risk Rationale:** A stake over the limit exposes the platform to a payout bigger than it accepts
  on one bet; a valid stake rejected at the limit is a lost bet.

**Preconditions**
- Runs separately from other scenarios, in one thread.
- The balance is reset (`POST /api/reset-balance`) before each stake from the table.

**Steps**
1. Select an upcoming match.
2. Enter the stake from the table and try to place the bet.

**Expected Result**

Rejected stakes are blocked in the UI with the message and rejected by the API.

| Stake | Expected |
|---|---|
| 0.99 | Rejected, "Minimum stake is €1.00", balance unchanged |
| 1.00 | Accepted, balance decreased by €1.00 |
| 100.00 | Accepted, balance decreased by €100.00 |
| 100.01 | Rejected, "Maximum stake is €100.00", balance unchanged |
