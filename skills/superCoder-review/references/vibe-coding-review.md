# 需求交付前的 Vibe Coding Code Review

本协议是 superCoder 交付链内主动审查、报告落账与修复闭环的事实来源。Vibe Coding 在这里是 AI 辅助编码的审查 profile（`VIBE_CODING`），不是假定已安装的工具或插件。普通独立 code review 的路由和只读边界不变。

## 自动触发与范围

- 需求授权范围内的功能、BUG 修复或完整任务已形成实现候选时，在声明需求完成、设置 `goal_complete: true` 或最终 CP5 之前，自动路由到 superCoder-review；无需用户再次说 review。仅分析/方案、文档审阅和单纯账本整理不因本规则启动产品审查或修复。
- STAGED_CHECK 与 GOAL_RESULT 均执行此关卡；它属于当前授权目标的交付闭环，不是下一完整单元的启动许可。未完成的其他 MR 不会因本轮审查被自动启动。
- 审查本需求从实施基线到当前候选的累计变更，覆盖各 MR、已提交/暂存/未暂存及相关未跟踪文件；不能只看最后一个 MR 或一次 `git diff` 的默认输出。先依据契约和变更索引界定文件，再有界查看 diff 与必要调用链/消费者。无 Git 时用已记录基线、文件清单和摘要；基线缺失须说明可证明范围，不伪造完整覆盖。
- 候选绑定需求/项目 ID、Plan revision、交付 MR 集合、基线引用和最终文件摘要，包含源码、测试、配置、Schema/migration 及实际依赖。各 MR 的既有审查仅在版本/证据仍有效时可复用，仍须核需求整体接线和跨 MR 契约；同一候选的有效整体审查可复用，不为触发而重复审查。

## 审查执行

superCoder-review 负责组织和落账，所有代码/方案 review 及修复回审必须派发独立 subAgent；每轮使用新审查上下文（可用 collaboration 时 `fork_turns: none`），不得由实现者在原对话中切换角色自审。审查 subAgent 可以使用真实可用的原生审查能力，或在自身隔离上下文执行 review.md；这里的 fallback 只替换引擎，不替换独立 subAgent。无独立 subAgent、派发失败或没有真实返回时记录 NOT_RUN / DELIVERY_REVIEW_ISOLATION_REQUIRED，阻断目标完成，不能以主 Agent 自审或虚构 ID 代替。

派发只给原始需求/验收、Plan/MR 必要约束、冻结候选/基线、精确路径与必要依赖、真实测试/运行证据。禁止继承实现对话、实现者推导、自我评价、预设 findings 或预期 PASS。subAgent 只读产品及账本状态，只能输出 findings/审查报告，不修代码、不改 Gate/完成状态；报告可由其写到指定 reviews 路径或由父 Agent 原样保存并引用原始返回。记录真实 agent/派发引用、实现者 ID、候选摘要和上下文清单，不声称使用不同模型。

修复回审重新派发新的 subAgent，提供当前候选、实际修复 diff、原 findings/关闭条件及真实验证；这些用于核对，不指定预期结论，也不传实现者辩解或整段修复对话。新审查者可报告真实新 blocker，不能复用已参与实现/修复的 Agent 作为独立 Reviewer。

派发要求针对组织者；已经按上述方式启动的隔离 Reviewer 直接只读审查，不递归派发 Reviewer。它的返回交父执行者处理，不能在该审查线程转为修复者。

按真实变化选择重点，不机械制造 findings：

- spec/prd/需求条目是否真实落地，是否遗漏约束、偷偷改变语义或扩大范围；实现与 Plan/MR 架构、数据/API 契约是否一致。
- BUG 按根因协议独立核原请求/异常/描述、当前人工确认目标及来源、入口绑定与非目标、根因与实际修复、用户原始请求的回归和正确业务结果；拒绝只改状态码/吞异常/空结果、用其他入口的单测代替原请求，或修改测试预期掩盖目标偏离。实际改动落入已确认不改的入口时，判定为未重新确认的范围偏离。普通功能的既有授权验收内返工、BUG 已确认目标内纠正均不逐 finding 追加确认；独立故障目标或业务验收/范围变更按根因协议新建/修订目标并确认，不借返工扩大授权。
- AI 生成的 API、符号、依赖与配置是否真实可用；真实入口到处理、存储/副作用和返回/UI 是否接通，是否由 mock/stub、占位或不可达代码冒充完成。
- 边界、权限、安全、错误路径、事务/并发/幂等、迁移与回退、兼容是否符合实际契约；只检查受影响机制，不把局部问题扩展成全仓审计。
- 测试是否发现并命中真实路径，断言能否证明验收与失败不变量；绿色数量、仅 happy path 或同一错误假设下的实现/测试不构成充分证据。
- 重复实现、无必要抽象、死代码、调试残留、敏感值和模块耦合是否造成具体风险。风格偏好与可选加固列观察项，不自动扩大产品返工。

## 报告与账本

STANDARD / CONTROLLED 使用 `../../superCoder/assets/templates/delivery-review.md`，实际审查后必须生成 `reviews/<project-id>-vibe-coding-r<N>.md`。无 findings 时也保留有范围、候选、实际检查、证据和局限的正式报告；它不是空占位或普通 CP PASS 文件。保留原始 native 输出或可解析引用；归一化报告不替换原证据。

finding 保留稳定 ID、严重度、类别、file:line/调用链、影响与来源、关闭条件、责任 MR/Task、修复/复核/验证引用，以及 OPEN / FIXED_PENDING_REVIEW / CLOSED / DEFERRED / OUT_OF_SCOPE。报告修订追加或建立后继 revision，保留旧候选和未通过的历史，不把旧 FAIL 覆盖为无来源 PASS。

- `gates.md`：只记录审查/修复/重检 Gate 结论、候选及报告 revision、未关闭项和允许动作，不复制报告全文。
- operations/execution：记录 finding → 原责任 MR/Task → 实际修复与影响，引用报告和验证。跨已验收 MR 的修复须重新打开其执行范围并通过 pre-edit guard，不借最终 MR 的允许路径越界；其他已验收单元保持事实。
- validation：保存真实针对性反例/回归、适用整体验证、当前摘要和日志；候选变化后的证据按 delivery-evidence.md 判断失效范围。
- current-task/progress/handoff/context/task-state：按 recovery-layout 分工保留当前报告/Gate 引用、未完成项与下一动作，不在六份文件复制 findings 表。

LIGHT 在 light-task.md 的独立 `Vibe Coding Code Review` 小节记录同等审查范围、finding/修复/复核和当前验证；允许在单文件内引用分节，不强制独立报告、三文件或 CP5。风险扩大先升级。最终业务摘要保持 Why/Who/What，技术报告由账本引用，不塞入需求摘要。

## 修复与重检

1. 独立审查 subAgent 先输出 findings 和关闭条件；父 Agent 保存真实返回并落账，Review 阶段只读，不直接修产品。
2. 对已确认、属于授权目标且执行契约允许的缺陷，由 execution 自动修复并记录，无需额外人工逐项批准。新发现的 BUG 按既有根因要求记录复现/原因与回归，不能只按审查建议盲改。纯独立 review 未授权修复时保持只读。
3. 改变公开契约、架构、权限、范围或跨 MR 边界时先修订 Plan/执行契约并重新检查；需要新交付单元或范围外授权时按推进模式处理，不借“自动修复”绕过阶段确认。范围外或真正未决决策记录并停止相关动作，不默认为允许。
4. 修复后重跑受影响反例/回归与必要整体验证，派发新的独立 subAgent 复核实际修复 diff、原关闭条件及新引入风险。代码/契约/测试变化使旧候选相关证据失效；不能用旧 PASS 或仅改变 finding 状态关闭问题。
5. 全部必修项关闭、阻断项为零、当前候选整体 review 与新鲜验证有效后，Ledger Audit/适用 CP5 才可批准目标完成。未关闭 blocker、NOT_RUN、不可解析报告或失效证据禁止完成声明。

遵守现有重试/恢复限制，不无限自动重跑同一失败；达到限制、无新证据/无进展或缺资源时保留未完成状态与下一动作。不得用固定轮数耗尽、风险静默降级或把明确缺陷改成观察项来制造 PASS。非阻断延期项说明来源、理由和责任单元，按原验收/风险接受规则裁决。

## 机器绑定

目标整体验收时在状态记录 `delivery_review`：`profile: VIBE_CODING`、`scope: requirement`、`scope_paths`（本目标累计文件及相关依赖的精确相对路径）、报告 path/result、候选 `code_digest`、报告 `evidence_digest`、`open_blocker_count: 0`、`open_required_fix_count: 0`。它与当前 MR 的 `review` 分开；LIGHT path 可同为 light-task.md。

还必须记录 `reviewer: {kind:subagent,agent_id,implementer_id,context_mode:fork_none,dispatch_ref}`，其中 agent_id 与 implementer_id 为真实且不同的执行身份，dispatch_ref 可回到实际派发/原始返回。按 state-automation.md 实际执行整体审查后，用 snapshot 的 `--delivery-path` 为每个累计路径计算摘要，再绑定报告。缺独立审查身份返回 DELIVERY_REVIEW_ISOLATION_REQUIRED；缺报告或未关闭计数返回 DELIVERY_REVIEW_REQUIRED / DELIVERY_REVIEW_OPEN；代码/报告变动不能复用旧绑定。CLI 检查身份声明/范围/摘要，不证明真的派发了 subAgent、候选覆盖完整或审查正确；实际派发和原始报告必须可复核。
