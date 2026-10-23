# v5 冻结技能独立只读关闭审查

## Findings 与结论

**未发现本次范围内的阻断问题。原 F1、F2、F3、F4 的指定绕过及关闭条件在 v5 中已关闭。** 对当前脚本和所读协议的有界质量审查，`decision: PASS`，无开放必修 finding；允许父执行者引用本报告关闭这些原发现。本结论不授予产品修改、目标完成、发布、CP5 或 Ledger Audit 放行。

本轮没有新增 finding。关闭判断来自当前代码、原问题/关闭条件、有界 v4→v5 差异及独立最小运行验证，不以实现者解释或测试数量作为依据。

## 原问题核对

下文 `v5` 为 `/private/tmp/supercoder-vibe-20261016/package-v5/skills/`；代码行号均指 `v5/superCoder/scripts/coder_state.py`。

| 原项 | 当前判断 | 代码与实际证据 |
|---|---|---|
| F1：非 ACCEPTED 状态写入 goal_complete | 已关闭 | `validate_shape:68-69` 拒绝该组合；init/transition 都先验结构，ACCEPTED 则调用 complete（`:431-432,462-463`）。probe 实际对 RUNNING、VERIFYING、READY + true 提交 transition，均返回 `STATE_TRANSITION_INVALID`，三份机器状态文件原字节不变。最终 STANDARD/LIGHT 缺 delivery_review 均拒绝，合法最终转换均成功。 |
| F2：正式报告路径经 .. 或 symlink 冒充 reviews | 已关闭 | `guard_delivery_review:233-241` 先拒绝绝对路径/父目录分量，再核解析后真实位置和 `.md`。probe 用现存、非空、摘要匹配的 validation 文档，分别经 `reviews/../validation/a.md` 和 `reviews/alias.md -> ../validation/a.md` 提交最终转换，均得到 `DELIVERY_REVIEW_REQUIRED`，原账本不变。LIGHT 内联最终转换仍成功。 |
| F3：单元/整体链接身份绑定不一致 | 已关闭 | 单元 `code_digest:137-144` 与整体 `delivery_code_digest:192-207` 都调用 `scope_file_entry:183-189`；该函数对链接调用 `scope_link_identity:152-180`，绑定每跳原始 readlink、路径标签及最终解析目标。原先 v4 只在整体接入的算法现在成为共同函数。详见下方四类反例及消费者验证。 |
| F4：非最终 ACCEPTED 初始化跳过单元审查 | 已关闭 | init 的 `:431-432` 对任何 ACCEPTED 调 complete，不以 goal_complete 决定是否核单元证据。probe 分别在 STANDARD/LIGHT 下提交非最终 ACCEPTED，缺 review、缺 reviewer、缺 validation 三类均拒绝，分别返回 `COMPLETION_EVIDENCE_FAIL` / `DELIVERY_REVIEW_ISOLATION_REQUIRED`，均无机器状态文件落盘；合法 STANDARD ACCEPTED 初始化与后续 complete 检查成功。 |

## F3 关闭及修复风险验证

最小必要不变量是：同一冻结候选的文件身份变化，应让单元和整体的旧证据同时失效，并在验收写入或启动下一单元前阻断；普通文件的既有摘要及旧账本只读行为应保持。v5 通过复用已有身份算法实现该目标，没有新增独立状态或另一套链接语义。

独立 probe 为下列场景各自创建全新的临时合成仓库，通过真实 `execute()` 路径执行 init、VERIFYING transition、snapshot、ACCEPTED transition、complete 和 start-next；没有执行或迁移指定测试副本：

1. `alias.py` 在两个同字节普通目标之间改向。
2. `alias.py -> hop-a.py -> target-a.py` 改为 `hop-b.py -> target-a.py`，最终目标完全相同；alias、两个 hop 和 target 均列入 code_paths，排除遗漏范围的解释。
3. `dir/app.py` 的目录链接分量从 `dir -> a` 改为 `dir -> b`，两边文件同字节。
4. 链接自身被替换为同字节普通文件。

四类场景的实际结果一致：

- snapshot 返回的单元摘要和整体摘要均变化；对同一范围，两种摘要相等。
- 仍用旧 review 的 ACCEPTED 转换返回 `VERIFICATION_STALE`；仅刷新 review 的 code_digest 后，旧 validation 仍使转换返回 `VERIFICATION_STALE`。每次失败均比较全部机器文件原始字节，账本不变。
- 合成地重新绑定当前机器证据后，合法 ACCEPTED 转换与 complete/start-next 成功。随后再改变链接原始身份，start-next 检查及实际切换到下一 MR 的 transition 均拒绝，账本不变。因此不是只在最终整体关卡才发现单元陈旧。

此外，probe 实际核对普通文件的 code_digest 和 delivery_code_digest 与旧二元项序列公式一致；没有证据字段的旧非最终 ACCEPTED 机器状态仍可通过 read。当前改动会使旧 symlink 候选的单元证据失效，这是原 F3 所需的行为，不能把它当成应保留的兼容能力。

这批 probe 的 review、reviewer、validation command、CP 与来源文件明确是 **synthetic**，只用于验证机器分支，不能证明真实命令执行、真实 review/派发或产品验收。当前源码的独立只读审查本身由本 Reviewer 完成；没有把 synthetic 身份当作真实派发证据。

## 协议与机制审查

- `state-automation.md` 现在明确单元与整体共享文件身份算法，并明确任何 ACCEPTED init 均走 complete；与脚本调用链一致。snapshot 仍只输出摘要，不自行授予 PASS 或更新证据。单元验收和 start-next 共用 `guard:293-300`，整体审查只在 goal_complete 时增加检查。
- `vibe-coding-review.md` 仍要求新隔离 Reviewer、必要原始输入、父执行者修复、新 Agent 回审；已隔离 Reviewer 不递归派发。无可用 subAgent 则阻断，CLI 只核声明而不证明派发真实性的边界明确。
- 正式报告、原始输出、稳定 finding/关闭条件、授权范围、受影响验证、LIGHT 内联和累计只读 scope 不扩大 allowed_paths 等职责，在所读文件中未发现直接冲突。
- v4→v5 有界代码差异是将单元接入共同文件项函数、从整体函数提取相同逻辑。共享原语直接消除两个消费者的身份语义分叉，普通文件保留旧哈希形状。该正确性修改不含性能/算法贡献或复杂机制必要性的主张，定向反例及写入不变量是适用验证，不机械要求消融。

## 运行证据

- v5 `coder_state.py` SHA-256：`15aad0ef46877f44798d24d59687dd31bf1da1c346f919bf64adab211d7c7c8d`。
- 独立 probe：`/private/tmp/supercoder-v5-closeout-proof/probe.py`。
- 实际命令：`python3 -B /private/tmp/supercoder-v5-closeout-proof/probe.py`；最终运行退出码 **0**。
- 实际 stdout 保存：`/private/tmp/supercoder-v5-closeout-proof/output.json`。四类链接场景均有 `unit_changed: true`、`delivery_changed: true`、`stale_review: VERIFICATION_STALE`、`stale_validation: VERIFICATION_STALE`、`ledger_unchanged_on_failure: true`、`fresh_rebound_accepted: true`、`stale_start_next_and_next_transition_rejected: true`。
- probe 仅使用标准库，以 compile/exec 只读加载被冻结的原脚本，`-B` 禁止 pycache；所有合成 repo/账本由另一个临时目录创建并自动清理。保留的新增文件仅为本报告及独立 probe/输出。

## 范围、产物类型与局限

- 只读检查 v5 `coder_state.py` 全部控制流、superCoder-review SKILL、review/vibe 协议、state-automation、decision-contract、delivery-evidence；读取指定 skill-review、skill-rereview、skill-review-final 三份报告和 audit-input-v5 中的脚本，仅对 v4/v5 coder_state 做有界差异核对。
- 审查对象为源代码与配套协议正确性，非 BRD/PRD/Plan/MR/正式 Coder 执行产物；专项文档 Checkpoint checklist 不适用。本报告不替代 Ledger Audit/CP5。
- 指定测试副本不是完整可运行仓库，仅阅读其输入/断言；未修改或执行副本，未把它们记为完整套件 PASS。副本新增单元用例主要覆盖多跳情形；目录分量及链接改普通文件由本轮独立 probe 补核，不能声称它们已经成为包内持久回归测试。
- 未读取父实现对话、其他用例目录、其他报告或 `/Users/workspace`；未修改被冻结技能/测试，未用外部服务，未递归派发。
- 未验证真实 harness 身份/派发、实际业务累计 scope 是否完整、报告内容质量、实际产品环境、并发文件更改、recover 的完整故障矩阵或端到端交付路由。代码/摘要自洽不能证明这些外部事实；本次 PASS 仅针对指定原 findings 的关闭与所读变更的有界质量审查。
