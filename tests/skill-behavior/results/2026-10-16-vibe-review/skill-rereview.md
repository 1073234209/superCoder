# 冻结技能独立只读回审

结论：**不建议放行“单元/整体审查门禁均已完整生效”的主张。** 原 F1、F2 的指定绕过路径已静态关闭；原 F3 的“最终目标改为另一同字节文件”反例已关闭，但链接本身的候选身份仍未完整绑定。另发现初始化非最终 ACCEPTED 单元仍跳过单元审查门禁。以下不是运行测试后的 PASS/FAIL，也不是 CP5 或 Ledger Audit 放行。

路径说明：下文 `v3/` 表示 `/private/tmp/supercoder-vibe-20261016/package-v3/`；`tests/` 表示同级 `audit-input-v3/`。本报告对既有问题和新增发现分别说明来源，不把既有遗漏描述成 v3 新引入。

## Findings

### F4 — MEDIUM / CORRECTNESS：init 仍能在没有单元审查的情况下写入非最终 ACCEPTED 状态

- 位置：`v3/skills/superCoder/scripts/coder_state.py:385-397`，关联 `:65-68`、`:224-225`、`:256-263`、`:423-426`。
- 证据与静态触发链：向尚无机器账本的项目提供合法状态，设置 `stage: ACCEPTED`、`goal_complete: false`，不提供 `review`、`validation`。`validate_shape()` 不检查这些验收证据；init 新增的 complete guard 只在 `goal_complete` 为 true 时执行，因此该输入直接进入 commit，写入权威及投影（LIGHT 为单文件）。随后 read 只核结构/投影并返回 ACCEPTED。相比之下，正常 transition 到相同阶段会执行 complete guard，并要求当前单元的 review、隔离身份、validation 和适用 CP5。
- 契约来源：`v3/skills/superCoder-execution/references/execution.md:41` 要求无独立审查不得验收；`v3/skills/superCoder/references/shared/state-automation.md:54-55` 区分所有单元 review 与目标完成，并说明当前单元 ACCEPTED 不等于 goal_complete。init 被描述为新任务初始化，并未定义为可跳过验收检查的历史 ACCEPTED 导入接口。
- 影响与限度：新账本可持久化并对只读消费者宣称“当前单元已验收”，实际没有任何单元审查/验证证据。后续显式 complete/start-next 仍会拒绝，不据此声称能绕过下一单元启动或直接编辑产品代码；问题是验收事实写入不变量没有覆盖 init。这与“旧账本仍能只读”是不同情形。
- 来源：v2 已存在的遗漏；v3 为 init 增加仅目标完成分支的检查后仍保留。本项不是原 F1 的整体完成绕过仍然存在。
- 关闭条件：init 遇到 `stage == ACCEPTED` 时也验证当前单元 complete guard，或明确禁止通过 init 新建任何 ACCEPTED 状态、要求使用受检查的 transition。保留合法未验收初始化与旧账本只读兼容。补充 STANDARD、LIGHT 的 `goal_complete:false` ACCEPTED 初始化缺 review/缺隔离身份/缺 validation 负例，断言无状态文件落盘；保留合法验收正例。
- 测试现状：`tests/test_delivery_review.py:159-171` 的初始化负例仅设置 `goal_complete:true`；`tests/test_state_cli.py:64-66` 没有约束 init 必须处于未验收阶段。未发现上述非最终初始化反例覆盖。
- 置信度：HIGH（静态控制流明确）。

### F3 — MEDIUM / CORRECTNESS，部分关闭：累计摘要只绑定最终解析目标，链接载荷及中间链接身份仍可变化而不 stale

- 位置：`v3/skills/superCoder/scripts/coder_state.py:151-170`，关联 `:32-38`；单元摘要 `:136-143` 也不记录链接身份。
- 已修复部分：新增的 item 第三个分量记录最终解析后的仓库相对路径。因此原报告中的 `alias.py -> a.py` 改成 `alias.py -> b.py`，即使文件字节相同，整体摘要现在不同。`tests/test_delivery_review.py:184-197` 精确覆盖这个反例。
- 剩余反例：仓库内存在 `hop-a.py -> target.py`、`hop-b.py -> target.py`；将受审的 `alias.py -> hop-a.py` 改为 `alias.py -> hop-b.py`。两次 resolve 都得到同一 `target.py`，read_bytes 也相同，所以两次摘要 item 都是 `["alias.py", SHA256(target字节), "target.py"]`。链接的真实版本控制载荷发生变化，整体摘要却完全相同。即使 scope 同时列出 alias、两个 hop 和 target，这些路径的 item 仍全部不变，不是遗漏 scope 所致。
- 契约来源：`v3/skills/superCoder-review/references/vibe-coding-review.md:9-10,48,57` 要求冻结累计候选并使代码/契约变化后的旧绑定失效；`v3/skills/superCoder/references/shared/delivery-evidence.md:23` 要求输入变化后旧报告只对旧输入有效。`state-automation.md:57` 已明确允许仓库内 symlink 并说明绑定“解析目标身份”，但这个局部收窄不能证明链接候选本身没有变化。
- 影响与限度：机器检查仍可复用针对旧链接候选的整体报告；不能据此声称已有具体产品运行故障。若产品只消费当前解引用字节，两个候选可能行为相同；这种等价复用需要协议规定的独立差异核验，而不是摘要自动将其视为同一冻结候选。对非最终单元，现有 code_digest 连最终解析目标名也不绑定，原同字节 a→b 反例仍不会刷新单元 review/validation。
- 来源：原 F3 同一机制的残余边界，不是断言本次新增路径分量让已有摘要更弱。
- 关闭条件：拒绝 scope 路径自身及路径分量中的 symlink，或在允许链接时绑定链接类型、原始 readlink 载荷及相关链/分量身份；对单元和整体候选使用一致的链接新鲜度语义。补充多跳/分量链接、最终目标相同但链接载荷改变的负例（可连同全部依赖列入 scope），并证明旧绑定失效。若有意只承诺最终解引用内容等价，需明确修订可复用边界并落实独立差异复核，不能宣称摘要已绑定真实候选的所有链接变化。
- 置信度：HIGH（哈希输入可直接比较）；业务运行后果取决于链接消费方式。

## 原问题关闭核对

| 原项 | 当前静态判断 | 证据与保留限制 |
|---|---|---|
| F1 非 ACCEPTED 状态写 goal_complete | 已关闭指定绕过 | `coder_state.py:67-68` 将所有非 ACCEPTED + true 候选在形状验证阶段拒绝；transition 在写入前调用，ACCEPTED 分支调用 complete（`:409-426`）。init 的 true 候选也新增 complete guard（`:394-395`）。测试副本 `test_delivery_review.py:159-171` 含 VERIFYING/READY/RUNNING 的原账本不变断言及 init 负例；这只是覆盖核对，未执行。非最终单元初始化遗漏另见 F4。 |
| F2 正式报告目录归一化前检查 | 已关闭指定绕过 | `coder_state.py:196-204` 先拒绝绝对路径和 ..，再对 resolve 后目标验证 reviews 目录及 .md 后缀；指向 validation 的 symlink 即使存在、非空、摘要匹配也拒绝，逃逸项目根的链接由 scoped 拒绝。LIGHT 仍保留 light-task.md 例外。测试副本 `test_delivery_review.py:173-182` 覆盖 traversal 和 symlink 两种输入。 |
| F3 symlink 身份不参与累计摘要 | 部分关闭 | 原始 a→b 同字节反例已修复；最终目标不变时的链接载荷变化仍未绑定，见上文 F3。文档已从禁止 symlink 改为明确允许仓库内 symlink，不能再用原文档“全部禁止”作为当前缺陷依据。 |

未将 F1 的新形状约束导致旧非法 `goal_complete:true` 非 ACCEPTED 状态不可读另报为回归：该组合已被明确声明为非法完成状态，不能用旧兼容表述要求继续承认该事实。正常 ACCEPTED 旧状态缺整体报告仍可 read，新的验收则要求补审。

## 协议与核心机制核对

- 单元与整体审查现在都要求 `kind:subagent`、非空 agent/implementer/dispatch、不同身份与 `fork_none`；complete 和 start-next 的共有路径执行单元隔离检查（`:256-263`），整体审查另执行同样检查（`:181-188`）。CLI 仅核声明，不验证派发真实性；协议对此有明确诚实边界，不将其本身列为缺陷。
- `vibe-coding-review.md:14-20` 要求新隔离 Reviewer、只给原始输入、实现者修复、新 Agent 回审，并新增“已经隔离派发的 Reviewer 不递归派发”。未发现这一澄清削弱父执行者的真实派发义务。
- 正式报告、原始返回、稳定 finding/关闭条件、修复归属、受影响验证、LIGHT 内联和无 subAgent 时阻断，在已读协议中职责一致。零计数使用精确 int，bool/缺值不能通过。只读累计 scope 没有扩大当前 allowed_paths。
- 关键正确性不变量是“写入验收事实前核对应证据”及“候选变更使旧证据失效”。当前最小机制无需新增编排层；覆盖 init 与链接摘要输入即可针对性验证剩余问题。本轮不涉及性能、算法收益或复杂机制贡献主张，不机械要求消融实验。

## 范围、方法与局限

- 只读检查冻结 v3 `coder_state.py` 全部控制流、superCoder-review 的 SKILL/review/vibe 协议、state-automation、delivery-review 模板、delivery-evidence、artifact-root；有界核对主 SKILL、verification SKILL 和 execution/light-execution 中相关 review 路由。仅对 v2/v3 的 coder_state、state-automation、vibe 协议做有界差异核对。
- 读取指定原始 `skill-review.md` 的 findings/关闭条件及 `audit-input-v3/test_delivery_review.py`、`test_state_cli.py` 副本。测试副本不是完整可运行仓库，因此仅核测试输入、断言与覆盖，不迁移、不改路径、不执行、不声称任何实际测试结果。
- 未读取父/其他 Agent 对话、其他用例、工作仓库或 `/Users/workspace` 内容；未修改产品、冻结技能或测试；未调用外部服务。唯一写入为本报告。
- 产物类型：源代码及其协议的正确性回审，非 BRD/PRD/Plan/MR 等正式 Coder 执行产物验收；不据此输出文档 Checkpoint、CP5 或 Ledger Audit PASS。
- 未验证真实 harness 派发/身份、实际 cumulative scope 完整性、原始 review 内容质量、产品环境、并发文件变化或端到端交付。静态关闭判断不替代父执行者对当前 revision 定向测试原始输出的验收。
