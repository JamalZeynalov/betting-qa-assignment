@AGENTS.md

## Temporary: rules of the source frameworks

This project mirrors QA-Tests-UI, QA-Tests-API, qa_core and qa_core_ui.
Until their rules are ported here, follow them directly. Their entry files are imported below.

@~/PycharmProjects/QA-Tests-API/qa_core/AGENTS.md
@~/PycharmProjects/QA-Tests-UI/qa_core_ui/AGENTS.md
@~/PycharmProjects/QA-Tests-API/AGENTS.md
@~/PycharmProjects/QA-Tests-UI/.cursor/rules/ui-project-rules.mdc

### Where relative paths point
Paths inside the imported files are relative to their own project. Read the detailed docs from:

| Path in the rules | Read from |
|---|---|
| `qa_core/...`, or `docs/rules/common/...` and `docs/rules/api/...` in qa_core rules | `~/PycharmProjects/QA-Tests-API/qa_core/` |
| `qa_core_ui/...`, or `docs/...` in qa_core_ui rules | `~/PycharmProjects/QA-Tests-UI/qa_core_ui/` |
| `docs/rules/ui/...`, `docs/rules/global/...` in QA-Tests-UI rules | `~/PycharmProjects/QA-Tests-UI/docs/rules/` |
| `docs/rules/...`, `REVIEW.md` in QA-Tests-API rules | `~/PycharmProjects/QA-Tests-API/` |

### What this project overrides
1. Selenium WebDriver, not Playwright (the assignment requires it). The Selenium-era code is at QA-Tests-UI commit `40f8d69c5^`.
2. Nothing CompStak-specific: no database, Okta, Jira, LaunchDarkly, S3, Slack, UI coverage, `@allure.id`, `@bug`/xfail.
3. Tests fail on real defects of the build; they are not marked as known bugs.
4. When the imported rules conflict with `AGENTS.md` of this project, `AGENTS.md` wins.
