# Single Bet Placement: QA take-home assignment

Test strategy, manual testing and test automation for the "Single Bet Placement" feature
of a sports betting web app.

## Documents
| Part | Document | What is inside |
|---|---|---|
| A1 | [Test Plan](docs/TEST_PLAN.md) | 6 prioritized scenarios with risk rationale, steps and expected results |
| A2 | [Test Execution and Bug Reports](docs/TEST_EXECUTION.md) | results of the top 3 scenarios and 19 bug reports from execution and exploratory testing |
| B | [Automation](#framework) | Selenium + pytest framework, 1 UI E2E test and 1 API test (this README) |
| B | [Allure report](docs/automation_reports/allure-report.html) | the last run of both tests: steps, checks, attachments and failures |
| B | [Swagger coverage report](docs/automation_reports/swagger-coverage-report-betting-api.html) | API endpoints and status codes that the API test covers |
| C | [Strategy and Recommendations](docs/STRATEGY.md) | why these tests, what stays manual, recommendations |

Both reports are single HTML files from the run on 2026-12-02. GitHub shows HTML files as source code,
so clone or download the repository and open them in a browser. Nothing has to run.

## Contents
- [Setup](#setup)
- [Run](#run)
- [Reports](#reports)
- [Framework](#framework)
  - [Project structure](#project-structure)
  - [Layering](#layering)
  - [UI objects hierarchy](#ui-objects-hierarchy)
  - [Fixtures](#fixtures)
  - [Users and authentication](#users-and-authentication)
  - [Tests that spend money and parallel runs](#tests-that-spend-money-and-parallel-runs)
- [Tools](#tools)
- [Code quality](#code-quality)

## Setup
You need:
- Python 3.11+ (developed on 3.13)
- Google Chrome. Selenium Manager downloads the matching chromedriver.
- Java 11+ for the Allure CLI and the Swagger coverage report
- Allure CLI 2.x to build a report of your own run, e.g. `brew install allure`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env
```
Set `USER_ID` in `.env` to your user id. Git ignores `.env`.

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `https://qae-assignment-tau.vercel.app` | web app and API host |
| `USER_ID` | (empty) | user context: `user-id` query parameter in the web app, `x-user-id` header in the API |
| `HEADLESS` | `false` | run Chrome without a window |
| `API_COVERAGE_REPORTS_DISABLED` | `false` | skip the Swagger coverage report |

## Run
```bash
pytest                  # all tests
pytest -m ui            # UI tests only
pytest -m api           # API tests only
HEADLESS=true pytest    # headless Chrome
pytest -n 4             # parallel run, see "Tests that spend money and parallel runs"
```
Both tests fail on the current build because of real defects (see [Test Execution and Bug Reports](docs/TEST_EXECUTION.md)):
- UI: wrong payout and team order in the receipt, stale header balance (BUG-04, BUG-05, BUG-07).
- API: a negative stake is accepted (BUG-09).

## Reports
1. Allure report. Build and open it after a run:
   ```bash
   allure serve allure-results
   ```
   It shows every test as Given / When / Then steps.
   - API tests attach the request and the response of the place-bet call and of any call that fails unexpectedly.
   - UI tests attach a screenshot to every failed soft check. When a UI test fails, it also attaches a screenshot,
     the page HTML and the URL.
2. Swagger coverage report. The swagger-coverage plugin generates `swagger-coverage-report-betting-api.html`
   in the project root after every run. It shows which endpoints and status codes
   of the [OpenAPI doc](https://qae-assignment-tau.vercel.app/api/docs) the API tests cover.

## Framework

### Project structure
```
qa_core/        generic core: environment, users, API client (safe/raw), API models, Allure helpers, fixtures
qa_core_ui/     generic UI framework: BaseApp, BasePage, BaseBlock, HtmlElement, TextField, waits, driver
ui/             page objects of the app under test: Application -> Pages -> Blocks -> Elements
steps/          BDD steps: <layer>/<feature>_steps.py (given/when) and <feature>_verification_steps.py (then)
tests/          tests: <layer>/test_*.py (only call steps)
utils/          project fixtures (including random test data), constants, Swagger coverage
docs/           Part A and Part C documents, bug screenshots, automation reports, diagrams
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
There is one application under test, so `steps/` and `tests/` have no per-application level yet.

### Layering
![Test logical layers: fixtures and test data go only to the test; steps, pages, API and utils get no test data directly](docs/images/logical_layers.svg)

- Tests call only steps. Steps work with pages, the API and utils, and may call other steps and functions.
- Test data comes from fixtures, `parametrize` or `given_*` steps (e.g. the first upcoming match) and reaches
  the next steps as arguments; steps, pages and blocks hold no hardcoded test data.
- Assertions live only in `then_*` steps. A hard check comes first when the next checks make no sense
  without it (e.g. the receipt is displayed); all the other checks are soft.
- API calls go through `BettingAPI`: `api.safe` checks the status and returns the parsed body for positive steps,
  `api.raw` returns the raw response for negative steps.

### UI objects hierarchy
![UI objects hierarchy: application, page, block, then HTML element and simple custom element](docs/images/ui_objects_hierarchy.svg)

- Only the application class creates pages; blocks and elements are properties of pages and blocks.
- Locators are XPath on the element's tag and `id` (the app has no `data-testid`). They live in the most specific
  page or block: inline when used once, a `_<name>_locator` attribute when reused in the class,
  a `_<NAME>_LOCATOR` module constant when shared by classes of one file, a constant when shared by several files.
- A block appends its locators to its own XPath and searches from the page root,
  so a re-rendered block never gives a stale element.
- Waits are explicit (`CustomWait` on top of `WebDriverWait`); there are no sleeps.

### Fixtures
| Fixture | Scope | Purpose |
|---|---|---|
| `env` | session | settings from `.env` |
| `default_user` | session | test user (`UserCredentials`) |
| `matches` | module | match catalog (read-only) |
| `betting_api` | function | API client; a `given` step authenticates the user |
| `default_user_balance_reset` | function | restores the user balance before a test that spends money |
| `random_selection` | function | random bet selection (Home, Draw or Away) |
| `random_stake` | function | random whole-euro stake within the limits (1 to 100) |
| `driver` | function | fresh Chrome per test |
| `betting_app` | function | application object (entry point to pages) |

### Users and authentication
The user context is the `x-user-id` header (API) or the `user-id` query parameter (web app).
It is part of `UserCredentials`, so a new user needs new credentials and no changes in tests:
`api.authenticate_user(user)` sets `UserIdAuth(user)` for all further requests.

### Tests that spend money and parallel runs
Tests that place a bet or check the balance (UI or API) depend on the user balance, so they:
1. use the `<user>_balance_reset` fixture, which restores the balance before the test;
2. are marked `@pytest.mark.xdist_group("spending")`.

`qa_core/fixtures/hooks.py` splits the group by user (e.g. `spending_default_user`).
Tests of one user that spend money run on one worker one after another, and tests of different users
run in parallel. Read-only tests, such as the match catalog, need neither.

## Tools
| Tool | Why |
|---|---|
| Selenium WebDriver, pytest, `requests` | the required stack |
| Allure | step-by-step report with attachments |
| pytest-check | soft checks: one run reports every wrong value, not only the first one |
| PyHamcrest | readable hard checks (`assert_that`) |
| dacite | parses API responses into strict dataclasses, so a missing or unexpected field fails the test |
| pytest-xdist | parallel runs, grouped by test user |
| [swagger-coverage-py](https://github.com/JamalZeynalov/swagger-coverage-py) | API coverage against the OpenAPI doc |
| environs, python-dotenv | settings from `.env` |
| loguru | logging |
| Black, Ruff | formatting and linting |

## Code quality
```bash
black .
ruff check .
pytest --collect-only -q
```
GitHub Actions checks run the same three checks on every push. Black runs with `--check`, so it reports
problems and doesn't reformat the code.
Rules for AI coding agents working in this repository are in [AGENTS.md](AGENTS.md).
