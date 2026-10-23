# superCoder 模块索引

本文件只描述模块边界和维护依赖，不替代 `skills/*/SKILL.md` 的触发规则，也不复制各协议正文。执行任务时先进入 `skills/superCoder/SKILL.md`，再按路由读取具体子技能的 `references/` 或主技能公共资源。本索引中以 `skills/`、`harness/` 或 `tests/` 开头的路径均相对仓库根目录。

路径约定：本文件位于 `skills/superCoder/references/shared/`。共享资源已经打包在主技能目录 `skills/superCoder/` 内：模板在 `../../assets/templates/`，示例在 `../../assets/examples/`，配置在 `../../config/`。子技能不得读取包根 `shared/` 或工作区同名目录。

## 模块总览

| 模块 | 入口文件 | 职责 |
|---|---|---|
| skill_pack | `skills/superCoder/SKILL.md` / `skills/superCoder-*/SKILL.md` | 薄入口 + 多技能组合；每个子技能只承载触发、职责和路由 |
| decision_contract | `decision-contract.md` | Review、Ledger Audit、Checkpoint 等多协议组合时的统一决策字段、阻断映射和允许动作 |
| advancement_mode | `advancement-mode.md` | STAGED_CHECK（默认）/ GOAL_RESULT 的选择、阶段授权、完整单元确认和自动质量检查；独立于风险模式与执行范围 |
| state_automation | `state-automation.md` / `skills/superCoder/scripts/coder_state.py` | 新账本结构/路径/证据摘要检查、串行状态转换与中断恢复，旧账本显式兼容 |
| human_confirmation_gate | `human-confirmation-gate.md` / `../../config/human-confirmation-gate.yaml` | 分析阶段的证据扫描、来源点、阻塞问题、显式回答归因和重新分析状态机 |
| artifact_model | `artifact-model.md` / `../../assets/templates/task-and-mr.md` / `../../assets/templates/gates.md` | 保留开发阶段产物，只融合 Gate/Checkpoint 重复记录 |
| trace_contract | `trace-model.md` / `knowledge-card-contract.md` / `product-tree-contract.md` | 稳定资源引用、CAE/PROV 关系、Card manifest/section 与产品树治理 |
| planning | `skills/superCoder-planning/references/planning.md` | 分析、迁移评估、实施计划、MR 拆分和来源链路 |
| solution_design | `skills/superCoder-planning/references/solution-design.md` / `../../assets/templates/implementation-plan.md` | spec/prd/需求描述来源、Plan 整体架构/公共契约与 MR 详细设计分工、修订影响 |
| bug_root_cause | `skills/superCoder-bug-root-cause/references/bug-root-cause.md` | BUG、缺陷、回归、线上问题、热修和 P0/P1/P2 修复的根因证据链 |
| ledger_audit | `skills/superCoder-ledger-audit/references/ledger-audit.md` | 跨模型 / 跨工具恢复、完成态、下一 MR 切换和最终交付前的状态账本审计 |
| review | `skills/superCoder-review/references/review.md` | 用户明确要求 superCoder 时的代码审查、质量审核、回归风险评估和放行判断 |
| delivery_review | `skills/superCoder-review/references/vibe-coding-review.md` / `../../assets/templates/delivery-review.md` | 需求实现候选完成后主动审查累计变更、正式报告落账、范围内修复与新候选验证/回审 |
| execution | `skills/superCoder-execution/references/execution.md` | 恢复门禁、阶段转换、pre-edit guard、路径守卫、实现、验证和 Gate 状态回写 |
| checkpoint | `skills/superCoder-checkpoint/references/checkpoint.md` | 正式产物复核、依赖顺序检查、Blocker 处理和状态一致性 |
| verification | `skills/superCoder-verification/SKILL.md` | 声明完成、修复、通过、可提交前的新鲜验证证据门 |
| document_review | `skills/superCoder-checkpoint/references/document-review-checklist.md` | BRD、PRD、ADD、LLD、DBD、MR 和 Coder 产物的场景化 Review 清单 |
| prompts | `skills/superCoder-checkpoint/references/prompts/` | Generator、Reviewer、Fixer 三段式角色边界 |
| execution_guides | `skills/superCoder-execution/references/guides/` | 错误恢复和 CI/CD 集成 |
| main_skill_resources | `glossary.md` / `artifact-model.md` / `../../assets/templates/` / `../../config/` | 跨技能术语、Gate 融合模型、模板、配置和模块映射 |
| harness | `harness/*/tool-mapping.md` | 将“读文件 / 写状态 / 运行验证 / 派发 review”等通用动作映射到具体执行环境 |
| behavior_tests | `tests/skill-behavior/` | 行为压力测试规格与 RED/GREEN 结果，验证不同模型和 harness 是否遵守路由、阻断和完成前验证规则 |

## 读取路由

- Skill Pack 的薄入口和组合路由由 `skills/superCoder/SKILL.md` 负责。
- 单技能私有协议放在对应 `skills/<skill-name>/references/`。
- 跨技能公共资源只保留在主技能目录 `skills/superCoder/`：`references/shared/`、`assets/`、`config/`。
- 具体工具调用由 `harness/*/tool-mapping.md` 负责映射，协议正文不写 harness 专属工具名。
- 模块和文件映射由 `skills/superCoder/config/module-map.yaml` 记录，供维护校验使用。

## 模块依赖

| 下游模块 | 依赖模块 | 原因 |
|---|---|---|
| skill_pack | planning, bug_root_cause, ledger_audit, review, execution, checkpoint, verification | Skill Pack 只负责路由和组合，详细规则来自各子技能 |
| planning | human_confirmation_gate, checkpoint, templates, document_review, bug_root_cause | 正式分析和计划需要证据优先确认门禁、路径、产物结构、复核、场景化 Review 标准；BUG / 热修计划必须继承根因证据链规则 |
| review | decision_contract, checkpoint, document_review, ledger_audit | 仅在显式选择 superCoder review 时启用；Review 提供 findings，组合决策使用统一契约 |
| execution | human_confirmation_gate, planning, bug_root_cause, ledger_audit, checkpoint, templates, execution_guides | 编码执行必须继承分析门禁、任务链路、根因链、状态账本审计、路径守卫、验证门禁和偏差处理 |
| requirement_traceability | planning, execution, ledger_audit, checkpoint, templates | 在需求整体完成时生成最终落地摘要，并为新需求提供有证据的历史关联发现 |
| checkpoint | decision_contract, ledger_audit, bug_root_cause, document_review, prompts | Checkpoint 消费领域协议结论并负责流程放行、产物类型识别和角色分离 |
| verification | ledger_audit, checkpoint, execution, bug_root_cause | 完成声明必须基于新鲜验证、账本审计和场景化根因回归证据 |
| harness | skill_pack | harness 只分发和映射通用动作，不承载协议事实 |
| behavior_tests | skill_pack, ledger_audit, bug_root_cause, verification, review, checkpoint, execution | 行为规格和结果记录必须覆盖路由、阻断、执行前 readiness 和完成前证据门 |

## 单一事实来源

- Skill Pack 薄入口与组合路由：`skills/superCoder/SKILL.md` 与 `skills/superCoder-*/SKILL.md`
- 多协议统一决策契约：`decision-contract.md`
- 开发推进模式、阶段授权与完整单元启动确认：`advancement-mode.md`
- 机器状态块、验证绑定和可恢复转换：`state-automation.md`
- 分析阶段证据优先人工确认：`human-confirmation-gate.md`、`../../config/human-confirmation-gate.yaml`
- 开发产物职责和 Gate 融合：`artifact-model.md`、`../../assets/templates/task-and-mr.md`、`../../assets/templates/gates.md`
- 追溯对象、关系与状态：`trace-model.md`
- 需求卡片与产品树格式：`knowledge-card-contract.md`、`product-tree-contract.md`
- 分析、计划和 MR 拆分细则：`skills/superCoder-planning/references/planning.md`
- 开发输入、整体架构骨架与 MR 详细设计分层：`skills/superCoder-planning/references/solution-design.md`
- BUG / 热修根因证据链：`skills/superCoder-bug-root-cause/references/bug-root-cause.md`
- 状态账本审计：`skills/superCoder-ledger-audit/references/ledger-audit.md`
- superCoder 代码审查和质量审核细则：`skills/superCoder-review/references/review.md`
- 编码执行流程：`skills/superCoder-execution/references/execution.md`
- Checkpoint 规则：`skills/superCoder-checkpoint/references/checkpoint.md`
- 完成前新鲜验证门：`skills/superCoder-verification/SKILL.md`
- 场景化文档 Review 清单：`skills/superCoder-checkpoint/references/document-review-checklist.md`
- 角色提示词：`skills/superCoder-checkpoint/references/prompts/`
- 错误恢复和 CI/CD 集成：`skills/superCoder-execution/references/guides/`
- 多模型 / 多工具执行反馈：`skills/superCoder/references/agent-usage-feedback.md`
- 输出模板：`../../assets/templates/`
- 术语表：`glossary.md`
- 项目级配置示例：`../../config/coder-config-example.yaml`
- 模块映射：`../../config/module-map.yaml`
- harness 动作映射：`harness/*/tool-mapping.md`
- 行为压力测试规格与结果记录：`tests/skill-behavior/`

## 禁止重复承载的内容

- `skills/*/SKILL.md` 不复制详细矩阵、CP 表格、15 步流程或模板正文，只保留触发、职责和路由。
- `harness/*` 不承载 `.coder` 语义、根因矩阵或完成态规则，只做动作到工具的映射。Cursor 的装载由 `hooks/session-start` 注入 `skills/using-superCoder/SKILL.md` 和入口全文，不把协议复制进 harness。
- 本文件不承载协议正文，只记录模块边界和维护依赖。
- `skills/superCoder/config/module-map.yaml` 不承载自然语言执行规则，只记录可检查的文件映射。
- `skills/superCoder/assets/templates/` 不承载触发边界、任务是否可执行的判断规则。

## 修改同步检查

| 修改内容 | 必须同步检查 |
|---|---|
| 新增或移动协议文件 | `skills/`、本文件、`skills/superCoder/config/module-map.yaml` |
| 新增或调整 Skill Pack 子技能 | `skills/`、本文件、`skills/superCoder/config/module-map.yaml`、`tests/skill-behavior/` |
| 新增或调整 harness 分发 | `harness/`、本文件、`skills/superCoder/config/module-map.yaml` |
| 修改完成前验证规则 | `skills/superCoder-verification/SKILL.md`、ledger / checkpoint / execution / bug-root-cause 子技能、`tests/skill-behavior/` |
| 修改产物目录或状态文件规则 | planning / execution / checkpoint 子技能、`../../assets/templates/` |
| 修改人工确认状态、问题或恢复规则 | `human-confirmation-gate.md`、`../../config/human-confirmation-gate.yaml`、planning / execution / checkpoint / verification、`../../assets/templates/human-confirmation.md`、行为测试 |
| 修改推进模式、阶段授权或下一单元启动规则 | `advancement-mode.md`、入口与 planning / execution / ledger / checkpoint / review / verification、任务/Gate/进度模板、配置示例、README 和行为场景 |
| 修改 Review 标准 | review 子技能、checkpoint checklist、reviewer prompt |
| 修改 Generator / Reviewer / Fixer 边界 | checkpoint 子技能的 prompts、checkpoint 协议、document review checklist |
| 修改模块映射规则 | `skills/superCoder/config/module-map.yaml`、本文件 |


## 送审与恢复维护
- `recovery-layout.md`：STANDARD / CONTROLLED 六份状态/恢复正文的职责、引用、覆盖回写与旧介质收敛。
- `delivery-evidence.md`：规划验证、实施送审和修复回审的运行路径/场景覆盖、测试精度、候选冻结及差异证据。
