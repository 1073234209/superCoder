# v4 冻结技能独立只读回审

## Findings

### F3 — MEDIUM / CORRECTNESS，部分关闭：逐跳链接绑定仅接入整体摘要，单元仍可复用旧链接候选的 review/validation

- 位置：`package-v4/skills/superCoder/scripts/coder_state.py:137-144`，关联 `:152-202`、`:288-303`、`:457-461`。
- 事实：`code_digest()` 仍只把声明路径和最终文件字节写入哈希，没有调用新加的 `scope_link_identity()`，也不记录最终解析路径或文件类型。只有 `delivery_code_digest()` 绑定逐跳 readlink 与最终目标。单元验收和 start-next 的证据检查使用前者；非最终单元不调用整体 guard。
- 实际反例：在临时合成仓库中建立 `alias.py -> hop-a.py -> target.py`、`hop-b.py -> target.py`，把 alias、两个 hop、target 全部列入 code_paths。先为该候选生成单元 review/validation 绑定，再将 alias 改为 `hop-b.py`，其余输入与证据不动。新旧单元摘要完全相同，整体摘要不同。通过候选真实 `execute()` 调用链执行 RUNNING→ACCEPTED、`goal_complete:false`，转换成功落盘；随后 `check --action complete` 对同一旧证据返回 `ACCEPT_CURRENT_UNIT`。这不是遗漏依赖范围或伪造新 digest 才能触发的问题。
- 契约来源：`state-automation.md:53-55` 要求验收绑定当前内容与新鲜 review/validation；`vibe-coding-review.md:10,48` 规定各 MR 旧审查仅在版本/证据有效时可复用，代码/契约/测试变化使相关旧证据失效；`delivery-evidence.md` 的“候选、finding 与重检”明确输入变化后旧报告仅对旧输入有效。前次 `skill-rereview.md` F3 关闭条件也明确要求单元和整体使用一致的链接新鲜度语义。
- 影响与限度：机器账本可持久化非最终单元 ACCEPTED，但该单元 review/validation 仍绑定旧链接候选。整体关卡现在能识别该变化，不能据此声称已绕过最终整体审查；也不声称该同目标链接变化必然产生产品运行故障。问题是冻结候选证据自动复用语义不一致，没有经过协议所需的独立差异核验。
- 来源：前次 F3 已明确列出的既有残余，不是 v4 新增的回归，也不否认 v4 已修复整体多跳链接身份。
- 关闭条件：单元摘要也绑定链接类型、readlink 链/路径分量与最终解析目标，或在单元 code_paths 中明确拒绝相应 symlink；保留普通文件摘要/旧账本只读兼容。补单元同字节 retarget、多跳与目录分量链接、链接改为同字节普通文件等定向反例，证明旧 review 和 validation 阻断 ACCEPTED 写入且原账本不变；重新实际 review/validation 后合法转换仍可通过。
- 测试覆盖：只读副本 `audit-input-v4/test_delivery_review.py` 新增的多跳用例只更新 `delivery_review.scope_paths`，产品单元仍是普通 `app.py`，因此只能证明整体摘要修复，不能覆盖上述单元路径。
- 置信度：HIGH（静态调用链及独立最小运行反例一致）。

## 结论与关闭判断

**不建议宣称既有 findings 已全部关闭或单元/整体链接候选绑定均完整生效。** 本轮实际确认 1 项必修残余 F3；F1、F2、F4 的指定绕过已关闭。未发现可以独立证实的 v4 新引入 blocker。这不是 CP5、Ledger Audit 或完整交付放行。

| 原项 | 当前判断 | 证据 |
|---|---|---|
| F1 非 ACCEPTED 写入 goal_complete | 关闭指定绕过 | `validate_shape:67-68` 在初始化/转换写入前拒绝该组合；ACCEPTED 转换进入 complete。最小 probe 实际验证 RUNNING/VERIFYING/READY + true 均抛 `STATE_TRANSITION_INVALID`。原账本不变的完整转换覆盖仅从指定测试副本静态核对，未执行其套件。 |
| F2 正式报告实际位置 | 关闭指定绕过 | `guard_delivery_review:228-236` 拒绝绝对路径和 `..`，再检查解析后的目标确实位于项目 reviews 下且为 `.md`；指到 validation 的链接目标不会通过。LIGHT 例外保留。本轮静态核对，未把该项称为运行 PASS。 |
| F3 整体摘要最终目标和逐跳身份 | 整体部分关闭，单元仍开放 | `:152-202` 记录所有遍历到的 readlink 原始载荷及最终目标。probe 对相同最终 target 的 alias 多跳改向，实际观察整体摘要变化；静态检查中间链接/目录分量按同一 walker 消费。单元缺口见唯一 finding。 |
| F4 非最终 ACCEPTED 初始化跳过单元审查 | 关闭指定绕过 | `execute:426-427` 任何 ACCEPTED 都先调用 complete，`goal_complete` 不再决定是否检查单元证据。独立 probe 为 STANDARD/LIGHT 分别提供非最终 ACCEPTED 且无 review/validation，均返回 `COMPLETION_EVIDENCE_FAIL`，均未留下机器状态文件。 |

## 实际运行证据

- 被审 `coder_state.py` SHA-256：`b28d4ca5e09b9b9549f0c4372255008e8e6f895dd46f2d1c8ecad1a0c643afe9`。
- 独立 probe：`/private/tmp/supercoder-final-review-proof/probe.py`；执行命令：`python3 -B /private/tmp/supercoder-final-review-proof/probe.py`，退出码 0。它只使用标准库，以 `compile/exec` 只读加载被审脚本，关闭 pycache，合成 repo/账本位于新的 TemporaryDirectory，结束时清理。
- 关键实际输出：`unit_digest_unchanged_after_multihop_retarget: true`；`delivery_digest_changed_after_multihop_retarget: true`；`stale_unit_transition_accepted: true`；`stale_unit_complete_actions: ["ACCEPT_CURRENT_UNIT"]`。其余输出为上表初始化及形状检查结果。
- 合成证据/审查身份与 validation command 均明确标记 synthetic，只用来验证机器契约分支；没有声称这是实际产品 review、命令验证或真实 subAgent 派发。

## 协议与机制核对

- 独立 Reviewer、新上下文、父执行者修复、新 Agent 回审、无可用 subAgent 则阻断的规则互相一致；明确禁止已隔离 Reviewer 递归派发，没有削弱组织者派发义务。CLI 仅检查声明、不能证明身份或派发真实性的诚实边界仍然明确。
- 正式报告与原始输出、稳定 finding/关闭条件、修复归属和授权范围、受影响验证、LIGHT 内联及累计只读范围不扩大编辑权限的分工未发现新的直接冲突。未把 CLI 无法证明报告质量/覆盖完整本身作为缺陷。
- v4 的最小新增机制是 ACCEPTED 初始化复用已有 guard，以及在整体候选摘要中加入逐跳链接身份；它们与状态事实写入前核证据、候选变化使旧证据失效两个不变量直接相关。单元/整体相同不变量尚有两个不同实现语义，构成当前可复现缺口。本任务不含性能或算法贡献主张，无需机械设计消融。

## 范围与局限

- 只读检查 v4 `coder_state.py` 全部控制流，指定 state-automation、superCoder-review SKILL、review/vibe 协议及被引用的 delivery-evidence；读取指定两份旧报告和 v4 的 test_delivery_review/test_state_cli 副本；只对 v3/v4 coder_state 做有界差异核对。
- 审查类型为源代码及协议正确性，不是 BRD/PRD/Plan/MR/Coder 执行产物的 Checkpoint 验收；专项正式产物 checklist 不适用。
- 未读取父实现对话、其他用例、其他报告、工作仓库或 `/Users/workspace`；未改动被审技能/测试，未调用外部服务，未递归派发。新增仅为本报告及上述隔离 probe。
- 指定测试副本仅阅读，没有迁移路径、执行完整套件或伪称其测试通过；没有验证真正的 harness 身份/派发、实际累计 scope 完整性、报告内容质量、产品运行语义、并发文件更改或端到端路由。静态关闭及最小反例不能代替这些验证。
