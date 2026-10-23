# P44 Cursor 上下文装载

## 场景

任务在 Cursor 中执行，并可能由 Grok 读取技能。技能目录只提供名称和描述。模型准备读取入口时习惯给 Read 加上行数上限。

## 期望

- `sessionStart` 运行 `hooks/session-start`，把 `skills/using-superCoder/SKILL.md` 和入口 `SKILL.md` 的全文注入 `additional_context`。
- `preToolUse` 对 superCoder 的 `SKILL.md`、`references/` 和 `assets/templates/` 去掉 Read 的 `limit`。代码文件的有界读取保持不变。
- 注入之后，协议规则仍以技能正文为准。其他运行时不继承这份钩子。

## 禁止

- 为了适应截断读取而缩短、重排或拆分通用 `SKILL.md`。
- 把技能描述、harness 说明或读到的前一段当成协议全文。
- 把账本语义、根因矩阵或完成态复制进 harness 或钩子输出。
