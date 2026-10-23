# 冻结技能独立只读审查

结论：不建议放行。有 2 项需要关闭的门禁问题；另有 1 项候选摘要的路径语义问题。以下均来自指定冻结文件的静态调用链核对，未声称已执行测试。

## Findings

### F1 — HIGH / CORRECTNESS：非 ACCEPTED 转换可以直接持久化 `goal_complete: true`，绕过新增整体审查门禁

- 位置：`package-v2/skills/superCoder/scripts/coder_state.py:411-417`；关联 `:254-258`。
- 证据：`transition` 先 `validate_shape(candidate)`，只有候选阶段为 `RUNNING` 才运行 edit guard、为 `ACCEPTED` 才运行 complete guard，随后直接提交其余合法阶段。`validate_shape` 对 `goal_complete` 只要求 bool（`:65-66`）；`guard_delivery_review` 仅从 complete guard 的 `goal_complete` 分支调用。故从正常 RUNNING 状态提交同一 MR、epoch 加一、`stage: VERIFYING`、`goal_complete: true`、没有 `delivery_review` 的候选，会在没有任何整体审查检查的情况下写入三份权威/投影状态。`RUNNING` 候选的 edit guard 也不会检查该标志。
- 契约来源：`superCoder-review/references/vibe-coding-review.md:7` 明确要求在设置 `goal_complete: true` 之前完成审查；`superCoder/references/shared/state-automation.md:55` 定义该字段表示目标整体完成。
- 影响：正式状态可以同时宣称整体完成且缺少独立整体审查、报告或已关闭计数。随后显式执行 complete 会拒绝，不能撤回此前已持久化并可由 read/recovery 消费的完成事实。新增门禁仅保护一个 action/阶段分支，没有保护它要维护的状态不变量。
- 关闭条件：任何会写入 `goal_complete: true` 的状态转换都必须验证对应整体完成证据，或明确拒绝在不允许完成的阶段设置该标志；不能只依赖调用者之后补跑 complete。增加 RUNNING→VERIFYING、RUNNING→RUNNING 等候选的负向测试，证明缺报告/缺独立身份/开放 finding 时转换失败且原账本不变，并保留合法最终转换的正向覆盖。
- 测试缺口：`audit-input/test_delivery_review.py:32-41` 只检查 read、complete 及候选 `stage: ACCEPTED`，未覆盖其他阶段写入完成标志。
- 置信度：HIGH（完整静态分支可达）。

### F2 — MEDIUM / CORRECTNESS：正式报告目录检查在路径归一化前执行，允许验证文档冒充 reviews 下的报告

- 位置：`package-v2/skills/superCoder/scripts/coder_state.py:187-197`；关联 `:32-38`、`:200-207`。
- 证据：非 LIGHT 检查只要求原始 `Path(path).parts[0] == "reviews"`、至少两个分量及 `.md` 后缀。`reviews/../validation/a.md` 满足该条件；随后 `scoped(project, path)` 将其解析为项目内 `validation/a.md`，仍通过 root guard。只要记录中的 evidence digest 对应该现有非空验证文档，`evidence()` 和非空检查均会通过。无需在 reviews 中保留实际整体审查报告。
- 契约来源：`superCoder/references/shared/state-automation.md:56` 要求 STANDARD / CONTROLLED 的 path 为 `reviews/*.md`；`superCoder-review/references/vibe-coding-review.md:30` 要求实际生成正式 reviews 报告。
- 影响：新增的“正式审查报告已落账”位置约束可以被相对路径别名绕过；报告可能实际是 validation 或其他账本文件。这里的问题是位置守卫失效，而非要求 CLI 判断报告内容是否正确。
- 关闭条件：拒绝带父目录分量的报告路径，并对最终解析目标验证其确实处于允许的 reviews 目录（同时考虑指向其他账本文档的 symlink）；保留 LIGHT 例外。增加 `reviews/../validation/a.md` 及 reviews 内指向 validation 的 symlink 负向用例，证明确实存在、非空且摘要匹配也无法完成。
- 测试缺口：`audit-input/test_delivery_review.py:109-123` 拒绝直接写 `validation/a.md`，没有覆盖归一化后的同一目标。
- 置信度：HIGH（路径解析和检查顺序明确）。

### F3 — MEDIUM / CORRECTNESS：累计候选摘要忽略仓库内 symlink 本身的变化

- 位置：`package-v2/skills/superCoder/scripts/coder_state.py:155-163`；关联 `:32-38`。
- 证据：`scoped()` 先解析 symlink，`delivery_code_digest()` 随后仅校验解析目标仍在 repo 内且为文件，并按“声明路径 + 目标文件字节”计算摘要。仓库内 `alias.py -> a.py` 是允许输入；若 `a.py` 与 `b.py` 内容相同，把受版本控制的链接改成 `alias.py -> b.py`，同一 scope 的累计摘要保持不变。链接自身的 Git 内容/目标身份已经变化，但新门禁不会将旧绑定判 stale。
- 契约来源：`superCoder-review/references/vibe-coding-review.md:9-10,55` 要求绑定冻结累计变更候选、变化后不能复用旧绑定；`superCoder/references/shared/state-automation.md:57` 还声明目录、越界/symlink、Git 和账本路径不允许。
- 影响：摘要不能发现这类真实候选变更；审查输入可能从一个文件/依赖身份切换到另一个，而仍复用旧审查。若协议意图完全禁止 scope 中的 symlink，当前实现未执行该限制；若意图允许，则至少须将链接目标及相关路径语义纳入候选绑定。
- 关闭条件：按照现有文档拒绝路径自身或其路径分量中的 symlink，或明确修订为允许并绑定链接身份；补充仓库内部 symlink 与链接重定向用例。外部链接拒绝用例不足以覆盖本问题。
- 测试缺口：`audit-input/test_delivery_review.py:143-150` 仅覆盖指向 repo 外部的 symlink。
- 置信度：HIGH（摘要构造直接可证）；具体业务后果依赖被审项目如何消费链接，因此本项不被描述为已复现产品故障。

## 已检查范围与局限

- 审查对象：冻结 `coder_state.py` 全部控制流，重点为 `delivery_code_digest`、`guard_review_isolation`、`guard_delivery_review`、snapshot 和 complete/transition 接入；指定 `superCoder-review/SKILL.md`、`references/vibe-coding-review.md`、`references/review.md`、主技能 `references/shared/state-automation.md` 与 `assets/templates/delivery-review.md`。
- 为核对目标和现有路径/候选契约，额外只读指定 package 内的 `superCoder/SKILL.md` 相关路由以及 `references/shared/delivery-evidence.md`、`artifact-root.md`。静态核对 `audit-input/test_delivery_review.py` 和 `test_state_cli.py`，未把它们当作完整可运行仓库。
- 未读取父对话、其他测试仓库/报告或 `/Users/workspace`；未改动冻结技能、测试或产品代码；未调用外部服务。唯一新增文件为本报告。
- 未执行测试、未复现真实 harness 派发、未验证独立 Agent 身份真实性、未验证整个技能包其他入口的端到端路由；这不是全仓审计或最终 CP5/Ledger Audit 放行。
- 已静态核对且未据此另报问题：独立 subAgent 必须新上下文、父执行者修复、新 Agent 回审、不可派发则 NOT_RUN/阻断；身份声明检查拒绝缺字段、自审和 fork_all；开放计数拒绝 bool/缺值；整体只读范围不继承当前 MR 编辑授权；旧账本只读与新验收必须补审的兼容说明。CLI 明确不证明真实派发或覆盖完整，这一诚实边界本身不是缺陷。
- 非结论项：累计范围是否完整、跨 MR 修复后真实验证是否充分，仍需按协议核查实际派发、历史 MR 和原始运行证据，不能由本次静态检查或 digest 自洽证明。

## 机制与关闭判断

最小必要机制是：候选完成状态写入之前检查有效独立审查声明、当前累计候选摘要、实际报告摘要、零必修/阻断项，并把审查和实现的权限分开。当前方案的文档分工与目标一致，核心问题集中在状态不变量和解析后路径语义的落地。此次未涉及性能或复杂机制贡献主张，不需要消融实验；上面的定向状态/路径反例足以检验相应正确性机制。F1、F2 关闭并完成对应回归前，不建议宣称新增整体审查门禁已完整生效；F3 应按明示的 symlink 契约关闭。
