# Single Bet Placement: QA Take-Home Assignment

Take-home assignment for a QA role: test strategy, manual testing and test automation
for the "Single Bet Placement" feature of a sports betting web app.

> DRAFT: framework and both automated tests are implemented; Strategy (Part C) is in progress.

## Documents
| Part | Document | What is inside |
|---|---|---|
| A1 | [Test Plan](docs/TEST_PLAN.md) | 6 prioritized scenarios with risk rationale, steps and expected results |
| A2 | [Test Execution and Bug Reports](docs/TEST_EXECUTION.md) | results of the top 3 scenarios and 19 bug reports from execution and exploratory testing |
| B | [Automation](#tests) | Selenium + pytest framework, 1 UI E2E test and 1 API test (this README) |
| C | [Strategy and Recommendations](docs/STRATEGY.md) | why these tests, what stays manual, recommendations |

## Stack
- Python 3.11+ (developed on 3.13)
- Selenium WebDriver (UI) + pytest
- `requests` (API)
- Allure (reporting), PyHamcrest + pytest-check (assertions), dacite (API models)
- [swagger-coverage-py](https://github.com/JamalZeynalov/swagger-coverage-py) (API coverage against the OpenAPI doc)

## API documentation
- Swagger UI: https://qae-assignment-tau.vercel.app/api/docs
- OpenAPI JSON: https://qae-assignment-tau.vercel.app/api/docs?format=json

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env   # then set USER_ID
```
Chrome must be installed. The matching chromedriver is resolved by Selenium Manager.
Java 11+ is required to build the Swagger coverage report.

## Run
```bash
pytest                 # all tests
pytest -m ui           # UI tests only
pytest -m api          # API tests only
HEADLESS=true pytest   # headless Chrome
allure serve allure-results
```

### Swagger coverage report
Every API request goes through `CoverageListener`, so after a run the report shows
which endpoints and status codes of the OpenAPI doc are covered by tests:
`swagger-coverage-report-betting-api.html` (project root).
Disable it with `API_COVERAGE_REPORTS_DISABLED=true pytest`.

## Project structure
```
qa_core/        generic core: environment, API client (safe/raw), API models, Allure helpers, fixtures
qa_core_ui/     generic UI framework: BasePage, BaseBlock, HtmlElement, TextField, waits, driver
ui/             page objects of the app under test: Application -> Pages -> Blocks -> Elements
steps/          BDD steps: <layer>/<feature>_steps.py (given/when) and <feature>_verification_steps.py (then)
tests/          tests: <layer>/test_*.py (only call steps)
utils/          project fixtures, constants, Swagger coverage
```

```
steps/                               tests/
├── api/                             ├── api/
│   ├── auth_steps.py                │   └── test_post_place_bet.py
│   ├── balance_steps.py             └── ui/
│   ├── balance_verification_steps.py    └── test_place_bet.py
│   ├── common_verification_steps.py
│   ├── matches_steps.py
│   ├── place_bet_steps.py
│   └── place_bet_verification_steps.py
└── ui/
    ├── auth_steps.py
    ├── place_bet_steps.py
    └── place_bet_verification_steps.py
```
There is one application under test, so there is no per-application level in `steps/` and `tests/` yet.

### Layering
- Tests call only BDD steps (`given_*`, `when_*`, `then_*`).
- Steps work with the application, pages and blocks (UI) or with the API client (API).
- Pages are created by the application class only; blocks and elements are page/block properties.
- Locators live in the most specific page/block: inline when used once, `_<name>_locator` attributes when reused.

### Fixtures
| Fixture | Scope | Purpose |
|---|---|---|
| `env` | session | settings from `.env` |
| `default_user` | session | test user (`UserCredentials`) |
| `matches` | module | match catalog (read-only) |
| `betting_api` | function | API client; a user is authenticated in a `given` step |
| `default_user_balance_reset` | function | restores the user balance before a test that spends money |
| `random_selection` | function | random bet selection (Home, Draw or Away) |
| `random_stake` | function | random whole-euro stake within the limits (1 to 100) |
| `driver` | function | fresh Chrome per test |
| `betting_app` | function | application object (entry point to pages) |

### Users and authentication
The user context is the `x-user-id` header (API) or the `user-id` query parameter (web app).
It is a part of `UserCredentials`, so adding users means adding credentials, not changing tests:
`api.authenticate_user(user)` sets `UserIdAuth(user)` for all further requests.

### Tests that spend money and parallel runs
Tests that place a bet or check the balance (UI or API) depend on the user balance, so they:
1. use the `<user>_balance_reset` fixture (balance is restored before the test);
2. are marked `@pytest.mark.xdist_group("spending")`.

The group is split by user in `qa_core/fixtures/hooks.py` (e.g. `spending_default_user`),
so tests of the same user that spend money run on one worker one after another,
while tests of different users run in parallel: `pytest -n 4`.
Read-only tests (e.g. the match catalog) need neither.

## Tests
| Test | Layer | Why automated |
|---|---|---|
| `tests/ui/test_place_bet.py::test_user_places_single_bet_on_upcoming_match` | UI E2E | The core revenue journey and the only flow that crosses odds selection, the bet slip, placement, the receipt and the balance. The selection and the stake are random and the odds are read from the selected button, so the receipt is compared with the bet the user actually placed. The receipt then step fails fast if the receipt is not shown; every receipt value is a separate soft check, so one run reports every wrong value. |
| `tests/api/test_post_place_bet.py::test_user_tries_to_place_bet_with_not_allowed_stake` | API | Stake validation is a money rule that must hold on the backend. The UI blocks these values, so only an API test can prove the backend rejects them. Rejected bets spend no money, so the test is cheap and stable. |

Both tests are expected to fail on the current build because of real defects (see [Test Execution and Bug Reports](docs/TEST_EXECUTION.md)):
- UI: wrong payout and team order in the receipt, stale header balance (BUG-04, BUG-05, BUG-07).
  The missing selection in the receipt (BUG-06) is a manual finding: the receipt has no selection element to automate.
- API: a negative stake is accepted (BUG-09).
