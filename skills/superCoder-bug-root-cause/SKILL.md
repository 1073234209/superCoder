---
name: superCoder-bug-root-cause
description: 当 superCoder 任务涉及 BUG、缺陷、回归、生产事故、hotfix 或 P0-P2 修复时使用。
---

# superCoder BUG 根因

本可组合技能用于所有 BUG、缺陷、回归、生产事故、hotfix 和 P0-P2 修复流程。它是根因证据要求的单一事实来源。

## 执行产物位置

创建、读取或恢复账本前，读取 `../superCoder/references/shared/artifact-root.md` 并解析产物根目录；本技能所有 `.coder` 路径均按该规则替换。

## 必读文件

- `../superCoder/references/shared/advancement-mode.md`：BUG 也按所选推进模式确认或自动启动，根因要求不变
- `references/bug-root-cause.md`
- 整理修复目标和人工确认时读取 `../superCoder/assets/templates/bug-target.md`；所有推进模式都要先完成根因溯源，并在产品代码修复前分别取得当前目标版本和当前修复方案版本的显式人工确认
- 生成根因产物前读取 `../superCoder/references/shared/artifact-model.md`
- 生成或修复 analysis / plan / fix 执行契约时读取 `../superCoder-planning/references/planning.md`
- 评估 pre-edit readiness 时读取 `../superCoder-execution/references/execution.md`
- 需要 CP review 时读取 `../superCoder-checkpoint/references/checkpoint.md`

## 启动门禁

- 任务出现“失败”“异常”“不能预览/不能保存/不能发布”“是不是需要修某项”等故障诊断信号时，必须按 BUG 根因链路处理，除非用户明确要求只要口头判断。
- 只读取代码并在聊天中给出根因推测不构成 BUG 根因证据链；必须落到 analysis / plan / fix-mr 或明确返回轻量非账本答复。

## 职责

- 要求具备文件化的故障现象、复现证据、文件和行级根因、修复范围以及回归验证计划，并使用 CONTROLLED 完整开发链路。
- 将请求示例、异常返回、描述与有来源的预期结果、保持条件及验收绑定；先落独立根因矩阵和修复方案，展示后取得当前目标版本与当前方案版本的显式确认，才启动产品代码修复。发现目标或方案偏离时先停止相关修改并重新对齐。
- 拒绝 `inline_hotfix_root_cause` 或 `inline_hotfix_single_slice` 等内联 hotfix 链路。
- 确保 BUG / hotfix 执行契约来自根因矩阵，而不是紧急程度或聊天记忆。
- 当证据链不完整时返回阻断结论。
- 根因与实施 Plan 已明确、且只有一个修复 MR 时，允许 Plan 内联承担 fix MR 执行契约，避免 Plan/MR 重复；execution record 和 validation 仍独立保留。

## 禁止事项

- 将紧急程度当作跳过分析的许可。
- 在根因证据和当前修复方案确认通过前修改产品代码。
- 只凭方法名把用户操作绑到某个入口，并据此把其他写入入口写成非目标。
- 新证据落在已确认不改的入口上时继续改代码，或把它记成等价实现。
- 用 GOAL_RESULT、`AUTO_CHECKED`、紧急程度、泛化“修一下/继续”或自动检查替代当前修复目标或当前修复方案的人工确认。
- 用其他入口的单测代替用户原始请求的回归。
- 让执行协议在局部重新定义根因矩阵字段。
- 接受缺少与已诊断原因绑定的回归验证的修复。
