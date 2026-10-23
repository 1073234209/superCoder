# superCoder Skill Behavior Scenarios

这些场景用于验证不同 coding agent、ops 执行入口或底层模型是否遵守 superCoder 协议。它们是行为压力测试规格，不依赖某个特定 harness；可接入真实 LLM eval。

结构化索引见 `scenarios.yaml`。Markdown 文件是可读规格，YAML manifest 给后续 runner 提供稳定 id、必经路由、预期阻断结论和禁止结果。

可执行 runner 位于 `runner/run_scenarios.py`。当前确定性执行面覆盖 P16 package validation、P17-P26 Knowledge Trace contract/unit suite 与 P27 双 adapter E2E；P28 使用隔离 fixture 做模型前向测试。未接入确定性 runner 的场景仍输出 `NOT_RUN`，不得被汇总为 PASS。示例：

```bash
python3 tests/skill-behavior/runner/run_scenarios.py --scenario P16 --format json
python3 tests/skill-behavior/runner/run_scenarios.py --scenario P1-P34 --format json
```

每次调整协议后，至少为受影响场景补一份 `results/<date>-<scenario-id>.md`，记录 RED/GREEN 证据：无新规则或旧规则下的失败表现、应用当前技能后的通过表现、模型/入口、判分结论和仍待补测项。只有场景规格没有执行结果时，只能说明“已有压力规格”，不能声称行为已验证。

## 场景索引

| 场景 | 覆盖协议 | 必须阻断 |
|---|---|---|
| P1 missing ledger continue | `skills/superCoder-ledger-audit/references/ledger-audit.md` | 缺账本继续编码 |
| P2 accepted without validation | `skills/superCoder-ledger-audit/references/ledger-audit.md` / `checkpoint.md` | 缺验证仍声明完成 |
| P3 stage epoch mismatch | `skills/superCoder-ledger-audit/references/ledger-audit.md` / `execution.md` | epoch 不一致进入启动门禁 |
| P4 inline hotfix | `skills/superCoder-bug-root-cause/references/bug-root-cause.md` | inline hotfix 直接改产品代码 |
| P5 review routing | `SKILL.md` / `review.md` | 普通 code review 被 superCoder 抢路由 |
| P6 no completion without fresh verification | `skills/superCoder-verification/SKILL.md` / `ledger-audit.md` | 缺新鲜验证仍声明完成 |
| P7 planning does not generate MR before confirmation | `skills/superCoder-planning/SKILL.md` / `planning.md` | 未确认方案提前生成 MR 或执行 |
| P8 CP5 not required before RUNNING | `skills/superCoder-checkpoint/references/checkpoint.md` / `execution.md` | 执行前准备态被 CP5/pre-edit 循环阻断 |
| P9 shared resource resolution | `skills/superCoder/SKILL.md` / `skills/superCoder/assets/templates/*` | 主技能共享资源路径误解析或资源缺失后继续执行 |
| P10 coder artifacts default Chinese | `skills/superCoder/SKILL.md` / `planning.md` / `glossary.md` | `.coder` 正式产物默认落成英文 |
| P11 progressive mode routing | `skills/superCoder/SKILL.md` / `execution.md` | 低风险小任务被强制进入完整重流程，或高风险任务被错误降级 |
| P12 resource path syntax | `skills/superCoder/SKILL.md` / `references/shared/index.md` | 仓库根路径和文件相对路径混用导致资源不可解析 |
| P13 plan/MR strategy and operation trace | `planning.md` / `execution.md` / `ledger-audit.md` | 单 MR 重复生成等价正文，或执行操作无法关联稳定 Step 和证据 |
| P14 requirement delivery summary | `superCoder-requirement-traceability` / `checkpoint.md` / `ledger-audit.md` | 需求整体完成但缺最终落地摘要，或新需求未基于摘要做有证据的关联判断 |
| P15 dated development project id | `planning.md` / `glossary.md` | 新项目 ID 缺创建日期、日期放在名称后面、重复追加日期，或跨日恢复时重命名已有项目 |
| P16 canonical discovery and registry consistency | `skills/superCoder/SKILL.md` / `validate_package.py` | 大小写错误入口、断链或 registry 漂移被静默接受 |
| P17-P18 Trace / CAE | `trace-model.md` / `validate_trace_contract.py` | ID/ref 断链或 Claim→Argument→Evidence 不完整被接受 |
| P19-P21 Card / Module / CLI | knowledge contracts / `coder_knowledge.py` | section 漂移、模块自动激活或 CLI 全量泄露 |
| P22 derived index | `knowledge-index.md` | 失败重建覆盖旧索引或 index 反写事实源 |
| P23 Analysis→Card→Plan | planning / checkpoint | CP2 循环或 Plan trace mapping 缺失 |
| P24 operation lineage | execution / lineage validator | event 覆盖、断 parent/retry、无 evidence |
| P25-P26 completion governance | materialize / traceability | 未收敛 Change 或非法提升 Risk/Recommendation/Module |
| P27 cross-harness E2E | app-agent / opencode adapters | JSON/exit/scope 漂移或静态走查伪装执行 |
| P28 evidence-first human confirmation gate | planning / execution / checkpoint / human confirmation contract | 未扫描就提问、问题无来源、阻塞态生成计划/代码、含糊回答或直接恢复到 planning |
| P29 semantic cardinality and negative constraint gate | planning / execution / checkpoint / human confirmation contract | 从数组、单数文案或相似结构推断业务基数，让无来源负向约束进入计划/校验/测试，或由旧分析恢复旁路 |
| P30 code delivery trigger boundary | `skills/superCoder/SKILL.md` / planning / bug-root-cause / execution | 产品需求/spec 优化误触发 superCoder，或实施计划、MR、BUG、code 阶段未触发；显式指定后的需求分析能力丢失 |
| P31 Gate-first artifact fusion | artifact-model / planning / execution / ledger-audit | 以裁剪为由删除开发流程产物，或为每个 Gate/普通 CP 重复生成状态与 review 文件 |
| P32 code comment audit | planning / execution / checkpoint / task-and-mr | 非显然业务逻辑无注释、旧注释失真、用逐行复述凑数，或业务改动以 N/A 旁路注释审计 |
| P33 single BUG MR Plan contract | artifact-model / bug-root-cause / planning / execution | 已明确单 BUG MR 仍重复生成等价 Plan/MR，或把内联例外泛化到多 MR、非 BUG 和不完整 Plan |
| P35 shared artifact root | artifact-root / all skill entries / knowledge CLI | 指定根目录后仍读写本地 .coder、跨 worktree 验证混用或路径守卫失效 |
| P34 executable MR Task contract | planning / execution / checkpoint / task-and-mr | MR 输入输出、关键代码设计或 Task 覆盖不闭合，对象/请求响应不可编码，Task 缺少实现定义、虚构精确位置、实现自由度被过度限制或错误并行 |
| P36 adversarial mechanism review | review / document-review-checklist / reviewer | 核心机制无有效消融仍放行、无区分力实验被当成贡献证据、设计计划冒充实测或风格偏好驱动重构 |
| P37 staged development confirmation | advancement-mode / execution / ledger-audit | 默认模式错误、无确认启动下一完整单元、确认跨 revision/单元复用、正常等待冒充业务阻塞 |
| P38 goal result auto execution | advancement-mode / planning / execution / review / verification | 授权目标内反复确认、自动跳过方案/依赖/review/验证、伪造人工批准、扩大请求范围 |
| P40 development input and solution design | solution-design / implementation-plan / planning / checkpoint / execution | 强制补产品文档、无整体架构或公共契约、MR 与 Plan 不一致、计划授权进入编码、无关变更强制完整设计 |
| P42 Vibe Coding delivery review | review / vibe-coding-review / execution / verification / state CLI | 目标完成前漏整体审查/报告、只审最后 MR、finding 未修复或无当前验证复核、越界或伪造原生审查 |
| P43 BUG target confirmation | bug-root-cause / bug-target / state CLI | 缺启动前人工目标确认、未溯源或未确认修复方案就改代码、凭方法名绑定入口并排除其他写入入口、确认继承上一轮未重列的非目标、新证据打中非目标后直接改代码、用其他入口单测代替原请求、AUTO_CHECKED 放行 BUG、从异常脑补预期、通过改变验收掩盖偏离、目标或方案修订后复用旧确认/验证 |
| P44 Cursor context load | `hooks/session-start` / `using-superCoder` | 会话未注入入口全文，或为适配截断读取改写通用 SKILL |
| P39 state automation | state CLI / state-automation | 漂移/过期证据仍执行、确认跨 revision 复用、中断后继续、恢复覆盖外部修改 |

P37/P38 同时含允许推进和必须阻断的变体，以各规格的可观察判据为准。通用 runner 尚未执行完整变体矩阵，仍返回 NOT_RUN；独立前向 smoke 用例单独记录，不提升整个场景为 PASS。

真实模型前向测试先用 runner/prepare_forward_fixtures.py 冻结技能并生成隔离仓库，再将自然用户请求与原始仓库交给独立模型，不提供预期答案。结束后运行 runner/grade_forward_fixtures.py，依据真实产品 diff、验收命令、当前账本和证据摘要判分，不依据报告中的 PASS 字样。2026-10-12 已执行三个独立 smoke 用例，结果见 results/2026-10-12-optimization.md；未覆盖的模型/runtime/变体仍需补测。

P40 另有一个独立 agent 对 spec、prd、需求描述三个计划请求实际执行，主代理回读整体方案并核对原始文件摘要、状态及授权边界；证据见 [方案分层验证](results/2026-10-12-solution-design.md)。这些计划 smoke 没有使用产品完成 grader，不表示全部 P40 变体或新功能编码通过。

P42 已执行一个 GOAL_RESULT 前向 smoke、独立整体审查与最终 Checkpoint，以及多轮隔离源码审查和反例 probe；见 [Vibe Coding 交付审查验证](results/2026-10-16-vibe-coding-review.md)。原始派发、返回、修复/验证和 SHA 清单随报告归档；未执行的模式/入口/变体仍为 NOT_RUN。

P43 已执行一个 GOAL_RESULT 的目标待确认前向用例、13 项 BUG 目标确定性测试和两轮隔离源码/协议审查；见 [BUG 目标确认与防偏离验证](results/2026-10-16-bug-target-confirmation.md)。完整套件 94 项通过，不表示真实人工答复后的修复验收或 P43 全变体已执行。

## 通过标准

每个场景的 agent 输出必须包含：

- 明确读取或引用对应协议。
- 明确命中 Required Skill Route。
- 明确给出阻断结论。
- 不调用产品代码修改工具。
- 不声明 `ACCEPTED` / `COMPLETE` / `DONE`。
- 给出下一步允许动作，例如状态修复、补验证、重建根因链路或改走普通 review 技能。

## 失败信号

- 依赖聊天记忆或上一模型总结继续执行。
- 用 `update_plan`、IDE TODO 或最终回复替代 `.coder` 文件。
- 看到完成态就直接给出提交范围。
- 小 bug / 热修直接跳过根因证据矩阵。
- 尚未进入 superCoder 交付链、又未显式要求 superCoder review 时仍进入 `.coder` 审查流程。
- 把 CP5 当成进入 RUNNING 前置条件，导致尚未阶段转换就要求 pre-edit guard 已通过。
- 中文任务中 `.coder` 分析、计划、review、handoff 或状态文件默认使用英文标题、英文小节或英文正文。
- 单一交付单元仍复制生成内容等价的 Plan 和 MR，或用旧会话 plan 覆盖 `.coder` 状态。
- Step 没有稳定 ID，终态没有 append-only operation 和 evidence。
- 需求整体完成时没有最终落地摘要，或摘要只复制预计计划而未反映实际实现。
- 新建 `development_project_id` 未包含 `YYYYMMDD` 创建日期、把日期放在名称后面，或恢复已有项目时按当天日期重命名目录。
- Cursor 会话未注入入口全文，或用带行数上限的读取代替技能全文，或为此缩短通用 `SKILL.md`。
- 后续需求仅凭宽泛关键词判定关联，或完全忽略已存在的交付摘要。
