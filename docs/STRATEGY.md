# Strategy and recommendations

## Why these 2 tests

I chose the tests by three criteria: the highest risk to money and to the main user flow, one test per layer
with no overlap, and a run that is stable and cheap.

The UI test places a single bet on an upcoming match. This is the main revenue flow, and only an end-to-end test
shows that odds selection, the bet slip, placement, the receipt and the balance work together. One UI test is
enough; everything that can be checked below the UI belongs on the API level.

The API test tries to place bets with stakes that are not allowed. Stake limits are a money rule that has to hold
on the backend, and the UI can't prove it, because it doesn't let these values through.

The other candidates ranked lower. A stake above the balance needs extra bets before the check, while stake limits
need no special state.

## What is left manual and why

- Visual and UX checks, such as the layout and the filter feedback: the layout changes often, so automated checks
  would cost more to maintain than they save.
- Repeated clicks on "Place Bet": a regression test here has little value in frequent runs. In my experience,
  once this kind of bug is fixed with a disabled button or an idempotency key on the server, it doesn't come
  back, so the test would not pay off.
- A bet on a past match: the match list should return only upcoming matches, and the environment has no way to
  create a past one, so the test would depend on data it doesn't control.

## What the framework already gives for scaling

The framework follows the structure I use on real projects, so most of what a growing suite needs is in place.

- Tests read like BDD scenarios without feature files. Steps are plain Python functions with Given, When and Then
  decorators, so the Allure report shows readable scenarios, while the logic stays in code that is easy to debug,
  reuse and refactor.
- Checks of a result are soft. One run reports every problem, the failed step is marked in the report,
  and in UI tests each failed check attaches a screenshot.
- Every successful API response is parsed into a strict model, so a changed contract fails the test before
  any assertion runs.
- The Swagger coverage report shows which endpoints and status codes the API tests cover, which gives the API
  suite a coverage metric that grows with it.
- GitHub Actions checks run Black, Ruff and test collection on every push, pull requests included, so broken or
  low-quality code is caught before a merge.

## Recommendations for scaling

### 1. Scale the test runs and the test data

- Run tests in parallel by test users. Tests that spend money already run in one thread per user, so they never
  change the same balance at the same time. Adding users adds threads, and the number of users is balanced
  against the speed the run needs.
- Share data between parallel workers through a local SQLite database, the way my API projects share
  authentication tokens between workers.
- Keep data-driven test sets in CSV files. They are the simplest format to review, and they open both in an
  editor and in Excel.
- Add test data generators. Data can be generated before a run and kept only for that session in CI,
  or kept as a stable set in the repository, depending on what the test needs.

### 2. Prepare the architecture for scaling

- Keep UI and API tests in separate repositories. Each one has less code, and an AI assistant works with a
  smaller and clearer context. UI tests still use the API for setup, such as resetting the balance.
- Move everything reusable into shared `qa_core` and `qa_core_ui` repositories, connected to the test
  repositories as git submodules. `qa_core` holds the environment, authentication, API clients, models,
  database access and utils; `qa_core_ui` holds the base page objects, elements and waits for all UI projects.
- Keep the API knowledge in `qa_core`. A large system is usually split into services that share models and
  contracts, so API calls and models described in code show where each response goes without reading Swagger.
  Strict models also test the contracts: a missing or unexpected field fails the test as soon as an API changes.
- Create a project template on top of `qa_core` only at a large scale: when many teams write many different
  test projects and don't want to keep them in one repository. A new project then starts with the structure
  in place and goes straight to writing tests. A regular project doesn't need it.

## Open spec questions

- Minimum stake: Business Rules say €1.00, and Validation Rules say €1.01.
- A stake above the balance: the spec says "insufficient balance" but defines no error code or message.
- Payout rounding: the spec doesn't say whether the payout is rounded or truncated.
- Duplicate bets: `POST /api/place-bet` has no client request id. The server rejects a repeat only while the first
  request is still in progress, so a repeat sent a moment later creates a second bet, and a disabled button
  protects only the web UI. An `Idempotency-Key` header per bet attempt would let the server return the original
  result for a repeated key, which covers double clicks, network retries and parallel submits of the same bet.
