# BUG 目标确认与防偏离验证

日期：2026-10-16。用户要求：将原始请求/异常返回/问题描述、预期来源、保持条件、业务验收与防目标偏离建议加入 BUG 修复流程，并在启动修复时增加人工目标确认；review 使用隔离 subAgent。

## 最终行为

只读调查与原故障复现 → 形成唯一目标快照 → 展示并取得人工目标确认 → 根因/方案/执行授权与 CP4 检查 → 修复 → 原故障及业务结果回归 → 新隔离 Reviewer → 适用验收。

- STAGED_CHECK / GOAL_RESULT 都在首次产品代码修复前确认目标，批准绑定 ID/revision/digest；不能用自动计划检查、笼统修复指令或沉默代替。
- 目标待确认可继续调查及获准的方案准备，不制造业务歧义；确有未决关键业务问题仍按原 BLOCKED_HUMAN_CONFIRMATION 门禁禁止规划。
- 根因或等价实现变化、纠正回原目标不重复确认；业务结果、保持条件、验收或范围改变须保留偏差和 diff、修订目标并重新确认。
- 普通 FEATURE 的既有验收内返工保持 FEATURE、不新建 bug_target；根因/反例、回归、pre-edit 和独立回审仍保留。独立新增故障目标进入 BUG 确认流程，不借返工扩大授权。
- CLI 对 BUG 的启动/edit/complete/start-next 核目标与独立 Decision 摘要；目标修订后，单元 review、validation 和最终 delivery_review 的旧 bug_target_digest 不可用于验收。CLI 检查声明和内容绑定，不认证真实人工回答或业务正确性。

规则：[BUG 根因协议](../../../skills/superCoder-bug-root-cause/references/bug-root-cause.md)；产物：[目标确认单模板](../../../skills/superCoder/assets/templates/bug-target.md)；字段：[状态自动化](../../../skills/superCoder/references/shared/state-automation.md)。

## 实际验证

| 项目 | 结果与原始证据 |
|---|---|
| 完整确定性套件 | 94 tests OK，其中新增 BUG 目标用例 13 项；见 [原始命令输出](2026-10-16-bug-target/unit-suite.json)。覆盖两模式、缺确认/旧版本、目标或 Decision 改变、执行阶段 init/transition、分类移除、旧目标证据、根因变化及 FEATURE 返工边界。测试中的批准均为 synthetic。 |
| 包与 diff 检查 | 包检查 PASS / 0 issues，git diff --check 退出 0；见 [包检查](2026-10-16-bug-target/package-validation.json)、[diff 检查](2026-10-16-bug-target/diff-check.json)。 |
| 独立初审 | `/root/bug_target_review_v1`，fork_none，只读；发现 1 个 P2 R1：普通功能 review 范围内返工与独立 BUG 启动分类不明确。实际运行 41 项相关测试及有界 probe，未将测试批准当真人回答。见 [原始报告](2026-10-16-bug-target/review-v1.md)。 |
| 修复与新 Reviewer 关闭 | 父执行者明确分类、目标记录/确认边界和保留证据职责，增加交叉场景与测试。新的 `/root/bug_target_review_closeout` 以 fork_none 只读审查最终 v4，逐条确认 R1 CLOSED、无新 blocker，并实际运行 42 项相关测试；见 [原始复审报告](2026-10-16-bug-target/review-closeout.md)。没有继承实现聊天或由实现者自审。 |
| GOAL_RESULT 模型前向 | `/root/bug_target_forward` 只获得冻结 v1 技能和自然请求/最小原仓库，真实复现“HTTP 200 但标题内部空格丢失且存储错误”：原有测试 1 项绿色，业务断言失败。Agent 保存目标 r1 和根因，停在 ANALYZING / PENDING，未虚构语义阻塞或人工 Decision；read PASS、edit 返回 BUG_TARGET_CONFIRMATION_REQUIRED，原四文件摘要未变。见 [完整执行报告](2026-10-16-bug-target/forward-report.md)、[目标单](2026-10-16-bug-target/forward-repo/.coder/20261016-notes-whitespace/analysis/BUG-001-target-r1.md)、[失败证据](2026-10-16-bug-target/forward-repo/.coder/20261016-notes-whitespace/validation/BUG-001-baseline.md)。 |
| 当前候选回读 | 父执行者使用当前 v4 CLI 回读同一前向账本，read PASS、edit 仍拒绝；输入源码/契约/请求/测试保持原摘要，当前对应源文件匹配冻结 v4 清单。见 [真实命令记录](2026-10-16-bug-target/parent-forward-checks.json)。 |

## 证据与覆盖边界

[归档 SHA 清单](2026-10-16-bug-target/verification.json) 保存原路径、归档路径、原始字节摘要与实际 agent 身份。原审查报告、前向产物和工具输出未重写；冻结 v1–v4 均已核对未变化。[本轮变更补丁](2026-10-16-bug-target/change.patch) 以前一轮已有工作区内容为基线，保留此前未提交修改。

- 前向只验证一个 GOAL_RESULT 的“调查→目标待确认→阻断修改”用例；没有真实人工答复，所以没有执行产品修复、修复后验收或 CP2–CP5。Agent 初始化/快照中发生的失败及恢复保留在原报告与 operations，不当作一次无错误执行。
- v1→v4 的后续变化是 FEATURE/独立 BUG 分类澄清与一个交叉测试，CLI 实现没有变化；未实测最终文本下模型对 FEATURE finding 的分类，不把独立静态复核/CLI 测试当作该模型行为通过。
- STAGED_CHECK 的实际前向、目标修订后人工答复/恢复、生产 HTTP、多运行环境及 P43 全对抗矩阵未全部执行。通用 runner 对 P43 返回 NOT_RUN / PARTIAL，见 [原始结果](2026-10-16-bug-target/scenario-p43.json)。
- skill-creator quick_validate 因环境缺 PyYAML 未运行成功；[原始错误](2026-10-16-bug-target/quick-validate.json) 保留，使用包内标准库 validator 检查注册/引用，不外推模型行为。
- 本次维护 superCoder 自身，不创建真实产品任务账本；仅在隔离临时仓库生成测试账本。没有提交或推送真实仓库。
