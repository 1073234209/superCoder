# Cursor / Grok Harness

Cursor 不会自动读取本文件。生效的是已安装的会话钩子：

- `hooks/session-start` 在 `sessionStart` 注入 `using-superCoder` 和入口 `SKILL.md` 的全文。
- `hooks/strip-protocol-read-limit.py` 在 `preToolUse` 去掉 superCoder 协议文件 Read 上的 `limit`。

协议正文仍在 `skills/`。本文件不复制账本、根因或完成态规则。用户级注册在 `~/.cursor/hooks.json`，命令指向本仓库的这两个脚本。
