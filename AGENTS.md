# AGENTS.md

Rules for AI coding agents (Claude Code, Cursor, Codex) working in this repository.
The README explains how to run the project; this file explains how to change it.

## Project
UI and API test automation for the "Single Bet Placement" feature.
Stack: Python 3.11+, Selenium WebDriver, pytest, `requests`, Allure, pytest-check, PyHamcrest, dacite.

## Layers
- `qa_core/`: generic core: environment, users, API client (`safe` / `raw`), API models, Allure helpers, fixtures.
- `qa_core_ui/`: generic UI framework: `BaseApp`, `BasePage`, `BaseBlock`, `HtmlElement`, `TextField`, waits, driver.
- `ui/`: page objects of the app under test: Application → Pages → Blocks → Elements.
- `steps/`: BDD steps: given/when in `*_steps.py`, then in `*_verification_steps.py`.
- `tests/`: tests. They call steps only.
- `utils/`: project fixtures (incl. random test data), constants, Swagger coverage.

## Critical rules
1. Tests call only `given_*` / `when_*` / `then_*` steps. No locators, element calls, `with step(...)`,
   loops or API calls in a test body. One blank line between the Given, When and Then sections.
2. Steps use `@decor_given` / `@decor_when` / `@decor_then` from `qa_core.reporting.allure_annotations`.
   Step titles use positional placeholders only: `"{1.homeTeam}"`, never `"{match}"`.
   Arguments used in a title are passed positionally.
3. Assertions live in then steps only. Soft checks: `@check.check_func` above `@decor_then`.
   One hard check (no `check_func`) comes first when the next checks make no sense without it
   (e.g. the "Bet is not placed" step before the checks of a rejected bet,
   the receipt modal being displayed before the receipt checks).
   All the other checks of the result are soft, so one run reports every problem.
4. Pages are created only in the application class (`ui/applications/betting.py`) and reached through the `betting_app` fixture.
5. Steps work with pages and blocks, never with raw `find_element` calls. Never touch `driver` in steps.
6. Locators are XPath, built on the element's real tag and its `id` (the app has no `data-testid`).
   Store them by reuse: used once → raw value in the method; 2+ times in one class →
   protected class attribute `_<name>_locator`; 2+ classes in one file → `_<NAME>_LOCATOR`;
   several files → constant. Put each locator in the most specific block.
   In a block, `//...`, `./...` and `.//...` are appended to the full XPath of the block
   and searched from the page root (no stale elements after a re-render).
7. API calls go through `BettingAPI` only (`api.safe` for positive steps, `api.raw` for negative ones).
   Never call `requests` in steps or tests. Authenticate with `api.authenticate_user(user)` in a given step.
8. API models are `@dataclass` classes inheriting `BaseDataclass`, with camelCase fields as in the JSON.
   Parse responses with `to_model(Model, data)` (strict).
9. All imports at the top of the module, absolute, from the defining module. `__init__.py` files stay empty.
10. Never hardcode the user id or other secrets. They come from `.env`.
11. Tests fail on real defects of the build; they are never marked as known bugs (no `xfail` or skip for a known bug).

## Test data and money
- Nothing is assumed to be stable: read the balance with `GET /api/balance` before comparing it.
  The reset response may differ from the persisted balance.
- A test that places a bet or checks the balance (UI or API) uses the `<user>_balance_reset` fixture
  and is marked `@pytest.mark.xdist_group("spending")`. Read-only tests need neither.
- Never hardcode match ids: the catalog changes over time. API tests pick matches from the
  `matches` fixture; UI tests pick the first upcoming match shown on the page.

## Before you finish
```bash
source .venv/bin/activate
black .
ruff check .
pytest --collect-only -q
```
