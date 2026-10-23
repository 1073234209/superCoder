---
name: superCoder-verification
description: 在声明 superCoder 工作 complete、fixed、passing、accepted、ready to submit 或 safe to hand off 前使用。
---

# superCoder 验证

在说工作 complete、fixed、passing、accepted、ready to submit 或 safe to hand off 前，立即使用本可组合技能。

## 执行产物位置

创建、读取或恢复账本前，读取 `../superCoder/references/shared/artifact-root.md` 并解析产物根目录；本技能所有 `.coder` 路径均按该规则替换。

## 必读文件

- `../superCoder/references/shared/advancement-mode.md`：区分当前单元验收、下一单元启动和目标整体完成
- `../superCoder/references/shared/human-confirmation-gate.md`
- `../superCoder/references/shared/artifact-model.md`
- `CONTROLLED` 或涉及恢复、提交范围、下一 MR 时读取 `../superCoder-ledger-audit/references/ledger-audit.md`
- `CONTROLLED` 的 CP5 和最终交付决策需要 `../superCoder-checkpoint/references/checkpoint.md`
- 验证记录要求：LIGHT 读取 `../superCoder-execution/references/light-execution.md`，STANDARD / CONTROLLED 读取 `../superCoder-execution/references/execution.md`
- STANDARD / CONTROLLED 需求整体完成时读取 `../superCoder-requirement-traceability/references/requirement-traceability.md`；LIGHT 最终结果写入 light-task.md
- 需求实现候选完成时先路由 `../superCoder-review/SKILL.md`，读取 `../superCoder-review/references/vibe-coding-review.md`，核主动整体审查、正式/内联报告、修复及重检闭环，再做最终完成判断
- 被验证工作是 BUG / hotfix / P0-P2 时读取 `../superCoder-bug-root-cause/references/bug-root-cause.md`
- BUG 验收核原始故障、当前人工确认目标和业务结果/保持条件；代码绿色或响应码变化不足以证明修复，目标修订后的旧 review/validation 不得复用

## 职责

- 确认 `analysis_state` 不是 `BLOCKED_HUMAN_CONFIRMATION` 或 `HUMAN_INPUT_RECEIVED`，`analysis_gate` 已通过且未解决 `BLOCKING` 问题为零。
- 确认验证证据对当前代码和当前任务是新鲜的。
- 确保验证记录包含真实命令、真实输出、时间戳或运行上下文，以及明确的 pass/fail 结论。
- `CONTROLLED` 在交付声明前确保兼容 CP5 的账本审计通过；STANDARD / CONTROLLED 确保新鲜验证已写入独立 validation 文件并被 execution record、MR 与 `gates.md` 引用，LIGHT 写入 `light-task.md`。
- 如果证据缺失或过期，阻断完成声明，并说明下一步允许的验证动作。
- 需求整体完成时确认最终落地摘要存在，并与实际 diff、验证、遗留项和关系检索键一致。
- `goal_complete: true` 前核 `delivery_review` 的需求累计范围、当前代码/报告摘要、必修/阻断计数为零；STANDARD / CONTROLLED 报告在 reviews，LIGHT 在 light-task.md。缺失或陈旧先审查/修复/重检，不先宣告完成再补报告。
- 单元与整体 review 均须有实际隔离 subAgent 身份、派发与原始返回；审查者未参与该候选实现/修复且无实现对话继承，不能只凭主 Agent 自审或伪造 metadata 放行。
- 阶段开发检查模式可以确认当前单元已验收且正在等待下一单元人工启动；不得把正常等待写成目标完成。目标结果模式须检查授权目标内全部单元及实际 diff review 已闭合。

## 禁止事项

- 在新鲜证据存在前说 “done”、“fixed”、“passing”、“accepted”、“ready to submit” 或等价表达。
- 在代码变化后复用旧验证输出。
- 用最终回复、计划项或聊天摘要作为验证证明。
- 把失败或跳过的验证包装成成功的完成声明。
## Trace validation binding

启用 Knowledge Trace 时，Validation 记录必须包含 `validation_id,target_refs,command,result,evidence_ref,source_digest`，target 至少解析到 actual Change、Claim 或 Module。`NOT_RUN`、stale 或缺 evidence 不得形成 PASSED 或完成声明。
