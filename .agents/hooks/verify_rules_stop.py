#!/usr/bin/env python3
"""Block the agent from finishing until it self-verifies changes against project rules.

Shared stop hook for Claude Code (Stop) and Cursor (stop). Reads the list of
files changed this conversation (recorded by record_change.py), builds a
verification instruction with a doc-routing table, clears the state, and:

- Claude Code: prints {"decision": "block", "reason": <instruction>} so the
  agent continues with the instruction instead of stopping.
- Cursor: prints {"followup_message": <instruction>} which Cursor auto-submits
  as the next user message.

Loop guards: Claude Code sets stop_hook_active=true when the agent is already
continuing because of this hook; Cursor reports loop_count > 0 after the first
auto follow-up. Either one allows the stop, so verification runs exactly once
per user turn. Fail-open: any error exits 0 and the agent stops normally.

Temporary: the rule docs are read from the source frameworks (see CLAUDE.md).
"""

import fnmatch
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = Path(__file__).resolve().parent / "state"
STATE_MAX_AGE_SECONDS = 7 * 24 * 3600

# Rule docs of the source frameworks
SOURCE_PROJECTS = Path.home() / "PycharmProjects"
QA_CORE_RULES = SOURCE_PROJECTS / "QA-Tests-API/qa_core/docs/rules"
QA_CORE_UI_RULES = SOURCE_PROJECTS / "QA-Tests-UI/qa_core_ui/docs/rules"
UI_PROJECT_RULES = SOURCE_PROJECTS / "QA-Tests-UI/docs/rules"
API_PROJECT = SOURCE_PROJECTS / "QA-Tests-API"

BDD_DOCS = (
    f"{QA_CORE_RULES}/common/06_bdd_patterns.md, "
    f"{QA_CORE_RULES}/common/11_assertion_standards.md, "
    f"{QA_CORE_RULES}/common/19_assertion_anti_patterns.md, "
    f"{QA_CORE_RULES}/common/08_pytest_check_usage.md"
)

# Ordered: first matching row wins for a given file. (directory prefix, docs)
DOC_ROUTING = [
    (
        "qa_core/api_models/",
        f"{QA_CORE_RULES}/common/05_api_model_field_optionality.md, "
        f"{QA_CORE_RULES}/common/07_api_models.md",
    ),
    (
        "qa_core/api/",
        f"{QA_CORE_RULES}/common/17_api_framework_layering.md, "
        f"{QA_CORE_RULES}/api/02_api_framework_architecture.md",
    ),
    (
        "qa_core_ui/",
        f"{QA_CORE_UI_RULES}/ui/00_framework_architecture.md, "
        f"{QA_CORE_UI_RULES}/ui/01_page_objects.md",
    ),
    (
        "ui/",
        f"{UI_PROJECT_RULES}/ui/01_page_objects.md, "
        f"{UI_PROJECT_RULES}/ui/02_locators.md, "
        f"{QA_CORE_UI_RULES}/ui/05_locator_creation_rules.md",
    ),
    (
        "steps/api/",
        f"{BDD_DOCS}, {API_PROJECT}/docs/rules/api/03_step_patterns.md",
    ),
    (
        "steps/ui/",
        f"{BDD_DOCS}, {UI_PROJECT_RULES}/ui/03_step_patterns.md, "
        f"{QA_CORE_UI_RULES}/ui/03_step_patterns.md",
    ),
    (
        "tests/api/",
        f"{QA_CORE_RULES}/common/04_testing_standards.md, "
        f"{API_PROJECT}/AGENTS.md (Test Naming and Allure Mapping, Negative Test Assertions)",
    ),
    (
        "tests/ui/",
        f"{QA_CORE_RULES}/common/04_testing_standards.md, "
        f"{SOURCE_PROJECTS}/QA-Tests-UI/.cursor/rules/ui-project-rules.mdc",
    ),
]
FALLBACK_ROW = (
    "anything else -> AGENTS.md and the rule index in CLAUDE.md; "
    "pick the docs relevant to the change"
)


def conversation_key(data: dict) -> str | None:
    return data.get("session_id") or data.get("conversation_id")


def is_claude_code(data: dict) -> bool:
    return "stop_hook_active" in data


def relative_to_project(path: str) -> str:
    try:
        return str(Path(path).resolve().relative_to(PROJECT_ROOT))
    except ValueError:
        return path


def build_routing_rows(rel_paths: list[str]) -> list[str]:
    """One row per matched routing rule; first matching rule wins for each file."""
    matched_rules = set()
    unmatched = False
    for path in rel_paths:
        for pattern, docs in DOC_ROUTING:
            if fnmatch.fnmatch(path, pattern + "*"):
                matched_rules.add((pattern, docs))
                break
        else:
            unmatched = True
    rows = [
        f"- {pattern}** -> {docs}"
        for pattern, docs in DOC_ROUTING
        if (pattern, docs) in matched_rules
    ]
    if unmatched or not rows:
        rows.append(f"- {FALLBACK_ROW}")
    return rows


def build_instruction(rel_paths: list[str]) -> str:
    files = "\n".join(f"  - {p}" for p in rel_paths)
    routing = "\n".join(build_routing_rows(rel_paths))
    return (
        "RULE VERIFICATION REQUIRED before finishing. You modified:\n"
        f"{files}\n\n"
        "Do now:\n"
        "1. For each file, read the matching rule docs (below) with the Read tool.\n"
        "2. Review your actual changes (git diff <file> or re-read the edited sections) "
        "against every rule in those docs.\n"
        "3. Fix any violation you find, then briefly report what you verified and the result.\n\n"
        "AGENTS.md of this project and the overrides in CLAUDE.md win over the docs below.\n\n"
        "Doc routing:\n"
        f"{routing}"
    )


def prune_stale_state() -> None:
    cutoff = time.time() - STATE_MAX_AGE_SECONDS
    for state_file in STATE_DIR.glob("*.json"):
        if state_file.stat().st_mtime < cutoff:
            state_file.unlink(missing_ok=True)


def main() -> None:
    data = json.load(sys.stdin)

    if data.get("stop_hook_active"):  # Claude Code: already continuing due to this hook
        return
    if data.get("loop_count", 0) > 0:  # Cursor: follow-up already submitted
        return

    key = conversation_key(data)
    if not key:
        return

    if STATE_DIR.exists():
        prune_stale_state()
    state_file = STATE_DIR / f"{key}.json"
    if not state_file.exists():
        return
    changed = json.loads(state_file.read_text())
    state_file.unlink(missing_ok=True)
    if not changed:
        return

    instruction = build_instruction([relative_to_project(p) for p in changed])
    if is_claude_code(data):
        print(json.dumps({"decision": "block", "reason": instruction}))
    else:
        print(json.dumps({"followup_message": instruction}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - hook must fail open
        print(f"verify_rules_stop hook error (ignored): {exc}", file=sys.stderr)
    sys.exit(0)
