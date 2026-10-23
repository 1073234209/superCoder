from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SESSION = ROOT / "hooks/session-start"
STRIP = ROOT / "hooks/strip-protocol-read-limit.py"


class CursorHookTests(unittest.TestCase):
    def test_session_start_injects_entry_without_rewriting_protocol(self) -> None:
        completed = subprocess.run(
            [str(SESSION)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        payload = json.loads(completed.stdout)
        context = payload["additional_context"]
        self.assertIn("<EXTREMELY_IMPORTANT>", context)
        self.assertIn("全局硬约束", context)
        self.assertIn("路由表", context)
        self.assertNotIn("账本语义", context)

    def test_protocol_read_drops_limit_and_code_read_keeps_it(self) -> None:
        protocol = subprocess.run(
            [str(STRIP)],
            input=json.dumps(
                {
                    "tool_name": "Read",
                    "tool_input": {
                        "path": str(ROOT / "skills/superCoder/SKILL.md"),
                        "limit": 150,
                        "offset": 1,
                    },
                }
            ),
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(0, protocol.returncode, protocol.stderr)
        updated = json.loads(protocol.stdout)["updated_input"]
        self.assertNotIn("limit", updated)
        self.assertNotIn("offset", updated)

        code = subprocess.run(
            [str(STRIP)],
            input=json.dumps(
                {
                    "tool_name": "Read",
                    "tool_input": {"path": "/tmp/Example.java", "limit": 80},
                }
            ),
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(0, code.returncode, code.stderr)
        self.assertNotIn("updated_input", json.loads(code.stdout))


if __name__ == "__main__":
    unittest.main()
