# BUG 根因证据协议

BUG、缺陷、回归、事故、hotfix 和 P0-P2 不得使用 LIGHT，默认使用 CONTROLLED 并保留完整根因、Plan、执行契约、执行和验证链路。

## 修复启动顺序

产品代码修改前按这个顺序完成。两种推进模式和紧急程度都不豁免，不能跳步：

1. 溯源：在独立于目标快照的 `analysis/<id>.md` 写根因矩阵，包含现象、复现、`file:line`、结论、范围和非目标。
2. 方案：`plans/<id>.md` 引用根因结论和当前目标项，写明文件范围、步骤、回归验证和停止条件。
3. 确认：展示根因结论和当前方案版本，取得对该方案 ID/revision/digest 的显式人工确认。可与目标确认或当前单元启动合并为一次展示、一次回答，但分别绑定，不能互相代替。
4. 编码：确认后才进入 `RUNNING` 并修改产品代码。

`GOAL_RESULT` 的 `AUTO_CHECKED` 只适用于非 BUG 任务。BUG 修复方案必须是 `plan_confirmation: CONFIRMED`、`plan_approval_source: human`，并绑定 `fix_plan`。同一已确认方案版本内的等价实现和范围内返工不重复确认。方案范围、步骤或停止条件实质变化后旧确认失效，返回 `PLAN_CONFIRMATION_STALE`，重新确认后才能继续改代码。根因位置变化但方案正文未变时，不重复确认方案。缺少独立根因文件返回 `ROOT_CAUSE_REQUIRED`。

## 原始输入与目标确认

请求示例、异常返回和问题描述均可作为入口，缺少 spec/prd 不阻止调查。按实际可用信息保存脱敏原始输入及引用，记录环境/版本、必要身份/数据前提、发生时间和访问限制；不凭空补请求或把本地复现称为生产复现。异常返回只证明现象，不能直接推出预期业务语义。先查有效契约、代码、测试和历史决策；仍影响修复方向的预期缺口按 human-confirmation-gate 澄清，禁止把猜测写成验收。

使用 `../../superCoder/assets/templates/bug-target.md` 在 `analysis/<bug-id>-target-r<N>.md` 保存唯一的目标快照：稳定 BUG/目标 ID 和 revision、原始输入/复现前提、有来源的正确业务结果、必须保持条件、入口绑定、修复范围/非目标，以及目标项 → 原请求/场景 → 业务断言的验收映射。analysis 根因矩阵、Plan、MR 和测试只引用此目标版本及条目，不各自重定义预期。

**首次修改产品代码前必须人工确认当前目标版本，并且必须已经确认当前修复方案版本。STAGED_CHECK 与 GOAL_RESULT 都适用。** 先做只读调查和必要的非产品隔离复现，完成可核对的目标快照和根因矩阵后展示摘要、范围、关键验收、目标 ID/revision、入口绑定，以及修复方案的根因引用、文件范围和回归步骤。目标确认可与修复方案或当前单元启动合并为一次回答，但方案必须单独绑定当前 plan 版本。不能用一次泛化“修复这个 BUG”、全自动模式、`AUTO_CHECKED`、沉默或“你决定”替代对已展示目标或方案的确认。若已有真实、显式批准同一目标版本和同一方案版本的记录，核对后复用，不反复询问。

确认当轮必须同时列出：本次修复的入口、校验方式、明确不改的入口。用户先追问机制或实现层次时，随后的「确认」只绑定该轮重新列出的清单。上一轮出现过、本轮没有再次列出的排除项，不算已确认。

在 `decisions/<decision-id>.md` 原样保留明确人工回答及来源、回答者、时间、展示引用和绑定的目标 ID/revision/digest；机器状态记录 `task_kind: BUG | REGRESSION | HOTFIX | INCIDENT` 和 `bug_target`，结构见 state-automation.md。按风险紧急程度不免除此确认，P0-P2 使用相应 BUG/事故分类而非省略 task_kind。

本确认针对进入 BUG/回归/事故/hotfix 修复链的故障目标。普通功能交付 review 发现当前授权验收尚未达成，属于原功能目标的质量返工，继续现有自动修复/验证/独立回审闭环，不因 finding 称为“BUG”就另建目标确认点；BUG 任务在已确认目标内的返工同样不逐项询问。若发现独立故障对象，或需改变业务结果、验收/保持条件、范围，则进入新建/修订 BUG 目标及相应授权流程。不得把用户报告的 BUG 改称“功能优化”或把范围变化称为“内部返工”以绕过确认。

上述普通功能返工保留当前 FEATURE 分类，不新建 `bug_target`；仍为已发现缺陷保存根因、反例、修复和回归证据，并执行 pre-edit guard 与新隔离 subAgent 回审。独立故障进入 BUG 修复链时才声明相应 task_kind 并建立人工确认目标，不复用普通功能授权冒充该目标批准。

目标或修复方案已写明但尚待例行确认时，可完成分析、草拟方案及按模式获准的契约准备，记录 `bug_target.confirmation.state: PENDING` 和/或 `plan_confirmation: DRAFT_PENDING_CONFIRMATION`，以及 `manual_confirmation_required: true`、`manual_confirmation_reason: bug_target | fix_plan`。不进入 RUNNING，不修改产品代码。它不制造虚假的 Blocking Question，也不把已完成根因分析降级为需求不明。若确有未决关键业务问题，仍进入 BLOCKED_HUMAN_CONFIRMATION，遵守原门禁禁止规划。目标确认通过后重检根因、方案映射、依赖和 CP4；目标确认不代替修复方案确认、执行授权或质量检查。`AUTO_CHECKED` 不能把 BUG 方案标成已确认。

收到目标确认后只清除该目标的待确认原因；仍有 STAGED_CHECK 单元启动或其他必要审批时继续等待对应确认。若同一回答已明确批准两者，分别记录其绑定，不重复提问。

## 入口绑定

用户所说的操作先对照该业务字段的全部写入入口，再写修复范围和非目标。每个入口记录用户原话、页面或控件、方法与路径、代码位置，以及绑定来源。用户请求、页面调用、契约或日志是事实；只有方法名或注释与用户用词相似，是推断。

存在多个写入入口时，推断不能单独决定修哪一条，也不能据此把其余入口写成非目标。尚未绑定的入口保持待核对。入口没有列全，或用户操作仍只有推断绑定时，不得送目标或方案确认。

## 必需链路

```text
analysis/<id>.md（根因矩阵） -> plans/<id>.md（修复映射） -> 执行契约（单 MR Plan 或独立 fix MR） -> current-task -> operations/execution -> validation -> gates.md
```

根因和 Plan 已通过、只有一个不可再拆的修复 MR 且无需独立审批时，允许 `SINGLE_MR_PLAN`，不生成内容等价的 fix MR。Plan 必须补齐 MR 合约字段并成为 current-task 的活动执行契约。execution record 和 validation 始终保留；未发生偏差时不创建 deviation。

## 根因矩阵

`analysis.md` 至少记录：

| 字段 | 要求 |
|---|---|
| 故障现象 | 可观察异常、错误信息和影响范围 |
| 修复目标引用 | 当前目标快照 ID/revision/digest；原请求、实际异常、预期结果/来源、保持条件和可判定验收 |
| 复现证据 | 有界命令、接口、步骤或日志摘要 |
| 入口绑定 | 该字段的全部写入入口；用户操作对应的页面/控件、方法与路径、代码位置和绑定来源。推断绑定不得冻结非目标 |
| 根因定位 | `file:line`、调用链或数据流，不只写模块名 |
| 根因结论 | 区分代码事实与推断 |
| 修复范围 | 最小修复面和明确非目标；非目标只含已按事实绑定、且用户本轮确认不改的入口 |
| 回归验证 | 重放用户原始请求或已绑定的同一方法与路径；其他入口的单测不能代替 |

根因定位、复现证据、入口绑定或范围映射缺失时 CP2 必须 FAIL。用户操作只有推断绑定，或非目标排除了未核实入口时，同样 FAIL。

## 修复计划

`plan.md` 的每个修复单元必须引用根因结论 ID 和当前目标项，说明文件范围、步骤、回归验证和停止条件。每个代码/测试 Task 都映射到目标条目，禁止新增不服务于该目标的“顺便优化”。若拆分 MR，MR 只保留本单元的引用和执行细节，不复制整份根因矩阵。

## Pre-Edit Guard 扩展

- analysis、plan 和活动执行契约真实存在且 revision 链一致；`SINGLE_MR_PLAN` 时 Plan 标记 `execution_contract: true`；
- 当前修复单元引用根因结论 ID；根因文件独立于目标快照和 Plan，缺文件返回 ROOT_CAUSE_REQUIRED；
- 本次修改的入口都在当轮已确认清单内；准备改已确认不改的入口时停止，返回范围修订，不得编码；
- 当前目标的人工 Decision 真实可追溯，ID/revision/摘要一致；候选行为、Plan、当前 Task 和验证仍服务于该目标；缺确认返回 BUG_TARGET_CONFIRMATION_REQUIRED，绑定过期返回 BUG_TARGET_STALE；
- 当前修复方案的人工 Decision 真实可追溯，`fix_plan` 的 ID/revision/digest 与 `source_chain.plan` 一致，且 `plan_confirmation: CONFIRMED`；缺确认或 `AUTO_CHECKED` 返回 PLAN_CONFIRMATION_REQUIRED，方案正文或 Decision 变化返回 PLAN_CONFIRMATION_STALE；
- 至少一个验证能覆盖原故障，而非只遮蔽症状；
- `gates.md` 中 Analysis Gate 和当前 fix MR 的 CP4 已通过；
- 不使用 `HOTFIX`、`inline_hotfix_*`、`ad_hoc_fix` 或 null 占位链路。

失败时只允许补证据或修复计划，不得编码。

## 目标偏离与重新对齐

发现实际修复、测试或新证据偏离已确认目标时，立即停止相关产品修改，保存现有 diff；不得默认硬回滚或覆盖用户改动。在 `deviations/<id>.md` 记录原目标、当前偏差、原始证据、受影响的 Task/MR 与待定动作，回到分析核对原请求/实际入口和数据流。

- 根因位置变更、等价私有实现调整，或将跑偏实现纠正回原目标：不修改目标快照；更新 analysis、Plan/执行契约和受影响 Gate，保留人工确认，在授权范围与门禁通过后继续。不得每个内部修复都重新确认。已确认不改的入口、契约或用户操作不在此列。
- 正确业务结果、保持条件、验收口径、故障对象或范围/非目标改变：建立后继目标快照和修订影响，旧确认不得绑定新版本；再次展示并取得显式人工确认后才能恢复修复。真正业务歧义继续走 BLOCKED_HUMAN_CONFIRMATION；无歧义的例行重确认只阻止启动/修改。
- 新请求、日志或复现落在已确认不改的入口上，或修复需要改动该入口：这是范围修订。立即停止产品修改，保存现有 diff，记录 deviation，建立后继目标并重新确认。不得记成根因位置变化、等价实现或多补一个调用点。「问题没有修好」和另一条请求是新证据，不是改非目标的授权。
- 与原故障无关的新问题记录为范围外项，不塞进当前修复。需新完整任务/MR 或授权扩展时遵守推进模式与范围规则。

修订目标或代码后核实受影响的 Plan/Task/Gate、review/validation 失效范围；BUG 的单元 review、validation 和最终 delivery_review 额外绑定 `bug_target_digest`，新目标即使代码暂未改变也不能沿用旧目标的验收。只因根因分析文字改变而目标/代码未变，不机械作废目标确认。

## 回归与独立复核

至少重放用户给出的原始请求，或该请求已经绑定的同一方法与路径，验证原故障。保存修复前失败证据和修复后结果，并检查正确业务结果/必要副作用与保持条件。其他入口的单元测试通过不能代替这次验收。无法复现时如实记录限制与替代证据，未证明原目标达成不得声明修复完成；不为补 RED 破坏线上环境。返回 200、吞异常、空结果、跳过校验或同一错误假设下的绿色测试，均不能单独证明修复。

按 superCoder-review 的隔离规则，将原始输入、人工确认目标、真实候选和证据交给新 subAgent，独立核对“原问题 → 根因 → 修复 → 测试/业务结果”；不传作者辩解或预设结论。Reviewer 只读，父执行者修复，再由新的 subAgent 回审；完成仍须当前验证、Ledger Audit 和适用 CP5。

## 记录

诊断事实写入 analysis；编辑和重试写入 operations/execution record；回归验证写入 validation；真实偏差写入 deviation；状态与恢复写入 current-task/progress/handoff/context/task-state；Gate 结论统一写入 gates。

用户明确要求“只要口头结论 / 不落盘”时可给轻量诊断，但必须说明未建立可执行根因链路，不得声明可提交、已修复或已验收。
