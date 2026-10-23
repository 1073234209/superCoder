#!/usr/bin/env python3
"""Inspect duplicate recovery prose; apply reviewed bodies without changing state."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from coder_state import MARKER, StateError, atomic_write, lock, project_path, scoped

FILES = ("gates.md", "coder-current-task.md", "project-progress.md",
         "handoff.md", "context-summary.md", "task-state.md")
JOURNAL = ".recovery-transaction.json"
SCHEMA = "supercoder.recovery-consolidation/v1"
FRONT = re.compile(r"\A---\r?\n.*?\r?\n---(?:\r?\n|\Z)", re.S)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parts(text: str) -> tuple[str, str, str]:
    """Protect legacy metadata and the existing machine block byte for byte."""
    match = FRONT.match(text)
    head = match.group() if match else ""
    body = text[len(head):]
    states = list(MARKER.finditer(body))
    if (body.count("<!-- sc:state -->") != len(states)
            or body.count("<!-- /sc:state -->") != len(states) or len(states) > 1):
        raise StateError("STATE_FORMAT_UNSUPPORTED", "unbalanced or duplicate machine block")
    machine = states[0].group() if states else ""
    return head, body.replace(machine, "", 1) if machine else body, machine


def read_files(project: Path) -> dict[str, str]:
    texts = {}
    for name in FILES:
        path = scoped(project, name)
        if (project / name).is_symlink():
            raise StateError("INVALID_SCOPE", f"artifact must not be a symlink: {name}")
        if not path.is_file():
            raise StateError("LEDGER_INCOMPLETE", name)
        # Preserve line endings: a digest must bind the actual file bytes.
        texts[name] = path.read_bytes().decode("utf-8")
    return texts


def inspect(texts: dict[str, str]) -> dict:
    blocks = defaultdict(list)
    for name, text in texts.items():
        for block in re.split(r"\r?\n\s*\r?\n", parts(text)[1]):
            block = block.strip()
            if len(block) >= 80:
                blocks[block].append(name)
    duplicates = [{"sha256": sha(b), "files": ns,
                   "repeated_bytes": len(b.encode()) * (len(ns) - 1), "preview": b[:160]}
                  for b, ns in blocks.items() if len(set(ns)) > 1]
    return {"files": {n: {"sha256": sha(t), "bytes": len(t.encode()),
                          "lines": len(t.splitlines())} for n, t in texts.items()},
            "cross_file_duplicates": sorted(duplicates, key=lambda d: -d["repeated_bytes"]),
            "repeated_bytes_lower_bound": sum(d["repeated_bytes"] for d in duplicates)}


def validate_replacement(old: dict, new: dict) -> None:
    if set(old) != set(FILES) or set(new) != set(FILES):
        raise StateError("INVALID_SCOPE", "exactly the six recovery artifacts are required")
    for name in FILES:
        if not isinstance(old[name], str) or not isinstance(new[name], str):
            raise StateError("INVALID_PLAN", "artifact text must be a string")
        before, after = parts(old[name]), parts(new[name])
        if (before[0], before[2]) != (after[0], after[2]):
            raise StateError("STATE_CHANGE_FORBIDDEN", name)
    # Consolidation is not an opportunity to rewrite past Gate decisions.
    if parts(old["gates.md"])[1].strip() not in parts(new["gates.md"])[1]:
        raise StateError("GATE_HISTORY_LOSS", "preserve the complete prior Gate body as history")


def proposed(old: dict, plan: dict) -> dict:
    if (not isinstance(plan, dict) or plan.get("schema_version") != SCHEMA or set(plan.get("bodies", {})) != set(FILES)
            or set(plan.get("expected_sha256", {})) != set(FILES)):
        raise StateError("INVALID_PLAN", "reviewed bodies and six exact source digests required")
    new = {}
    for name in FILES:
        if plan["expected_sha256"][name] != sha(old[name]):
            raise StateError("SOURCE_STALE", name)
        body = plan["bodies"][name]
        if not isinstance(body, str) or not body.strip() or "<!-- sc:state" in body:
            raise StateError("INVALID_PLAN", f"nonempty prose without a machine block required: {name}")
        head, _, machine = parts(old[name])
        new[name] = head + body.rstrip() + "\n" + ("\n" + machine + "\n" if machine else "")
    validate_replacement(old, new)
    return new


def ensure_no_pending(project: Path) -> None:
    for name in (JOURNAL, ".state-transaction.json"):
        if scoped(project, name).exists():
            raise StateError("STATE_TRANSACTION_PENDING", f"recover {name} before consolidation")


def apply(project: Path, plan: dict, archive: Path) -> dict:
    archive = archive.resolve()
    if archive == project or project in archive.parents or archive.exists():
        raise StateError("INVALID_ARCHIVE", "use a new archive directory outside the project")
    with lock(project):
        ensure_no_pending(project)
        old = read_files(project)
        new = proposed(old, plan)
        # Keep original recovery prose and its unique details outside the active ledger.
        archive.mkdir(parents=True)
        for name, text in old.items():
            (archive / name).write_bytes(text.encode("utf-8"))
        (archive / "manifest.json").write_text(json.dumps(inspect(old), ensure_ascii=False, indent=2))
        journal = scoped(project, JOURNAL)
        atomic_write(journal, json.dumps({"schema_version": SCHEMA, "old": old, "new": new}, ensure_ascii=False))
        try:
            for name in FILES:
                if read_files(project)[name] != old[name]:
                    raise StateError("STATE_WRITE_CONFLICT", name)
                atomic_write(scoped(project, name), new[name])
            if read_files(project) != new:
                raise StateError("STATE_WRITE_CONFLICT", "final readback differs")
        except Exception:
            for name in FILES:
                current = read_files(project)[name]
                if current == new[name]:
                    atomic_write(scoped(project, name), old[name])
                elif current != old[name]:
                    raise StateError("STATE_RECOVERY_CONFLICT", "external write preserved; journal retained")
            journal.unlink()
            raise
        journal.unlink()
    return {"before": inspect(old), "after": inspect(new), "archive": str(archive),
            "state_changed": False, "semantic_review_required": True}


def recover(project: Path) -> dict:
    with lock(project, recover=True):
        if scoped(project, ".state-transaction.json").exists():
            raise StateError("STATE_TRANSACTION_PENDING", "recover coder_state transaction first")
        journal = scoped(project, JOURNAL)
        if not journal.exists():
            return {"recovered": False}
        data = json.loads(journal.read_text())
        if not isinstance(data, dict) or data.get("schema_version") != SCHEMA:
            raise StateError("INVALID_PLAN", "unsupported recovery journal")
        validate_replacement(data.get("old", {}), data.get("new", {}))
        current = read_files(project)
        if any(current[n] not in (data["old"][n], data["new"][n]) for n in FILES):
            raise StateError("STATE_RECOVERY_CONFLICT", "external write preserved")
        for name in FILES:
            if read_files(project)[name] not in (data["old"][name], data["new"][name]):
                raise StateError("STATE_RECOVERY_CONFLICT", "external write preserved")
            atomic_write(scoped(project, name), data["new"][name])
        journal.unlink()
        return {"recovered": True, "state_changed": False}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inspect", "apply", "recover"))
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--artifact-root")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--archive-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        project = project_path(args.repo.resolve(), args.artifact_root, args.project_id)
        if args.command == "inspect":
            result = inspect(read_files(project))
        elif args.command == "recover":
            result = recover(project)
        else:
            if not args.plan or not args.archive_dir:
                raise StateError("INVALID_PLAN", "apply needs --plan and --archive-dir")
            result = apply(project, json.loads(args.plan.read_text()), args.archive_dir)
        print(json.dumps({"result": "PASS_STRUCTURAL_ONLY", **result}, ensure_ascii=False, indent=2))
        return 0
    except (StateError, ValueError, OSError, TypeError) as exc:
        print(json.dumps({"result": "FAIL", "code": getattr(exc, "code", "INVALID_INPUT"),
                          "message": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
