#!/usr/bin/env python3
"""Record files changed by an AI agent during the current conversation.

Shared after-edit hook for Claude Code (PostToolUse on Edit/Write/MultiEdit)
and Cursor (afterFileEdit). Appends the edited file path to a per-conversation
state file consumed by verify_rules_stop.py at the end of the turn.

Fail-open by design: any error exits 0 so an edit is never blocked.
"""

import json
import sys
from pathlib import Path

STATE_DIR = Path(__file__).resolve().parent / "state"

# Paths that should never trigger rule verification.
NOISE_MARKERS = (
    "/.claude/",  # plan files, memory, settings of the harness itself
    "/.agents/hooks/state/",
)


def extract_payload(data: dict) -> tuple[str | None, str | None]:
    """Return (conversation_key, file_path) from Claude Code or Cursor input."""
    key = data.get("session_id") or data.get("conversation_id")
    file_path = (data.get("tool_input") or {}).get("file_path") or data.get("file_path")
    return key, file_path


def main() -> None:
    data = json.load(sys.stdin)
    key, file_path = extract_payload(data)
    if not key or not file_path:
        return

    normalized = str(Path(file_path).resolve())
    if any(marker in normalized for marker in NOISE_MARKERS):
        return

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_file = STATE_DIR / f"{key}.json"
    changed: list[str] = []
    if state_file.exists():
        changed = json.loads(state_file.read_text())
    if normalized not in changed:
        changed.append(normalized)
        state_file.write_text(json.dumps(changed, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - hook must fail open
        print(f"record_change hook error (ignored): {exc}", file=sys.stderr)
    sys.exit(0)
