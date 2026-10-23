#!/usr/bin/env python3
"""Drop Read limit on superCoder protocol files. Other reads stay bounded."""

from __future__ import annotations

import json
import sys


def allow() -> None:
    print(json.dumps({"permission": "allow"}))


def is_protocol(path: str) -> bool:
    normalized = path.replace("\\", "/")
    if "superCoder" not in normalized and "using-superCoder" not in normalized:
        return False
    return (
        normalized.endswith("/SKILL.md")
        or "/references/" in normalized
        or "/assets/templates/" in normalized
    )


def main() -> None:
    raw = sys.stdin.read()
    try:
        data = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        allow()
        return
    if not isinstance(data, dict):
        allow()
        return
    name = str(data.get("tool_name") or data.get("toolName") or "")
    if name not in {"Read", "read"}:
        allow()
        return
    key = next(
        (item for item in ("tool_input", "toolInput", "input", "arguments") if isinstance(data.get(item), dict)),
        None,
    )
    if key is None:
        allow()
        return
    tool_input = dict(data[key])
    path = str(tool_input.get("path") or tool_input.get("file_path") or "")
    if "limit" not in tool_input or not is_protocol(path):
        allow()
        return
    tool_input.pop("limit", None)
    if "offset" in tool_input:
        tool_input.pop("offset", None)
    print(json.dumps({"permission": "allow", "updated_input": tool_input}, ensure_ascii=False))


if __name__ == "__main__":
    main()
