# candidate-v1 独立只读审查原始报告

## 范围与结论

- 基线：`/private/tmp/supercoder-bug-target-20261016/before`。
- 候选：`/private/tmp/supercoder-bug-target-20261016/candidate-v1`，本报告未修改该目录或基线。
- Reviewer：独立新 subAgent `/root/bug_target_review_v1`，未继承父实现对话，未递归派发。
- 审查对象：本次相对基线 diff；重点检查 `coder_state.py`、BUG 根因协议、目标模板、状态自动化、推进模式、人工确认门禁，以及关联 planning/checkpoint/execution/review/verification 文档和测试。
- 结论：发现 **1 个 P2 协议边界问题**，未发现已证实的 P0/P1 或必须另列的代码绕过。建议关闭下列问题后再判断可交付。确定性测试通过不表示真实模型行为或实际人类确认已验证。

## R1 — P2：功能交付 review 的范围内返工与独立 BUG 启动缺少一致的分类边界

**位置**：`skills/superCoder-review/references/vibe-coding-review.md:25`（本次新增），关联该文件 `:47`、`skills/superCoder-bug-root-cause/references/bug-root-cause.md:11` 和 `:13`。

新规则要求“新的 BUG 修复启动同样须目标确认”，且 BUG 根因协议要求修复前展示特定目标版本，并记录该目标的 `bug_target` 与真实人工 Decision。另一方面，交付审查协议第 47 行明确规定：对已确认、属于授权目标且执行契约允许的缺陷，由 execution 自动修复，无需额外人工逐项批准；紧接着又要求对“新发现的 BUG”保留根因/回归证据。

候选已经说明**已有 BUG 目标确认**的原目标内纠正不反复确认，也说明无关新问题不塞进当前 BUG。它尚未明确处理**原任务是功能实现、没有 BUG 目标快照和专门目标确认**的中间场景。此时，“当前授权目标已确认”是否足以适用自动返工，还是因首次发现一个 BUG 而必须新建专门目标并暂停，读者无法从规则中唯一确定。它不是每条 finding 是否重确认的数量问题，而是首次进入 BUG 专门确认生命周期的适用边界问题。

**可复现场景**：

1. 用户授权在当前完整功能单元实现“保存标题时保留中间空格”，选择 GOAL_RESULT；范围、验收和实施契约明确。
2. 形成 FEATURE 候选；新的独立 review subAgent 发现实现错误地压缩中间空格，该行为违反原验收。修正仍在当前契约/允许路径内，无新增业务语义、故障对象或完整交付单元。
3. 当前从未展示/批准专门 BUG 目标版本，因此也没有 `bug_target`。
4. 按第 47 行，这是自动纠正原交付目标的范围内缺陷；按第 25 行和“所有 BUG”根因启动规则，它又可以被解释为首次启动新的 BUG 修复，需要人工目标确认。STAGED_CHECK 当前单元内部也有相同冲突。

**运行证据**：已在自己的临时目录创建并执行只用标准库及现有 fixture 的 probe：

```text
python3 -B /private/tmp/bug-target-review-probes-v1/review_boundary_probe.py

task_kind=FEATURE, GOAL_RESULT, 当前范围内编辑：
  exit=0, status=PASS, allowed_actions=[MODIFY_PRODUCT_CODE]

仅改为 task_kind=BUG、其他字段不变：
  exit=1, status=FAIL, code=BUG_TARGET_CONFIRMATION_REQUIRED
```

这条 probe 只证明机器门禁依赖分类，并不能证明哪条分类在真实模型中发生，也不是一个声称“FEATURE 可以绕过所有 BUG 规则”的独立代码漏洞。CLI 文档明确承认不能从自然语言/diff 推断 BUG；因此真正需要修复的是指导 Agent 作出该分类的协议。

**影响**：两个符合局部文字的执行者可在相同已授权返工上分别自动继续或停止索取专门确认。前者可能被审计认定违反新 BUG 启动规则，后者会把既有自动质量闭环扩大成新的确认边界；LIGHT 功能返工还可能因此意外触发完整 BUG 模式升级。独立新增故障若被泛化成“授权目标内缺陷”，也存在错误沿用普通功能授权的相反风险。

**关闭条件**：

- 明确给出可操作的判定：恢复当前授权目标原验收的质量返工，与独立新增故障对象/业务目标的 BUG 修复，分别适用哪条规则；不以“新发现”或“已确认”这类未区分确认类型的词代替判定。
- 对功能候选没有专门 BUG 目标确认的场景，明确是否/何时建立 `bug_target`、是否改变 `task_kind`，并与根因入口、“所有 BUG”门禁和交付自动修复文字一致。
- 保留真实独立 BUG 启动在两模式均须人工确认的要求，也保留原目标内修复所需的根因/反例/回归、pre-edit guard 与新独立 subAgent 回审。
- 补充交叉场景：FEATURE 候选 review 发现原验收未达成；已有已确认 BUG 目标的返工；与原目标无关的新故障。覆盖 STAGED_CHECK 与 GOAL_RESULT，明确预期推进动作。不可用 synthetic approval 冒充该场景真实人工确认或模型行为结果。

## 已检查且未另列 finding 的内容

- pending 例行目标确认与真正未决业务语义分开；前者允许分析/获准准备，后者继续受 BLOCKED_HUMAN_CONFIRMATION 的禁止规划规则约束。
- 已确认 BUG 的 edit、complete、start-next、RUNNING/VERIFYING/ACCEPTED init/transition 有结构与摘要守卫。删除 BUG 分类/目标标记的直接 transition 被拦截。
- 确认绑定目标 ID/revision/digest，Decision 单独存放并绑定摘要，目标不回写确认避免循环失效；目标变化和 Decision 变化均受检查。
- 目标修订而代码不变时，review/validation/final delivery_review 的 `bug_target_digest` 能阻止复用旧目标证据；代码变化继续受原摘要机制约束。
- 目标文本不变的根因位置/等价实现调整可沿用目标确认，后续代码证据仍需新鲜。
- 目标和 Decision 必须解析到项目 analysis/decisions 下的非空 Markdown；测试包含状态文档别名拒绝。
- 独立审查与新 subAgent 回审的组织者/Reviewer 角色边界明确；当前隔离 Reviewer 不递归派发。

上述是限定范围下的审查结论，不表示 CLI 能认证人工回答、Reviewer 身份、正文业务完整性或真实运行结果。候选文档已经明确这些验证边界，不能把其有意不证明的事实直接当作代码漏洞。

## 实际验证

全部使用 `PYTHONDONTWRITEBYTECODE=1 python3 -B`，避免在只读候选创建 pycache；fixture 状态写入独立临时目录。

| 命令（共同前缀 `python3 -B -m unittest discover -s candidate-v1/tests/skill-behavior/runner`） | 结果 |
|---|---|
| `-p test_bug_target.py -v` | 12/12 PASS |
| `-p test_state_cli.py -v` | 13/13 PASS |
| `-p test_delivery_review.py -v` | 16/16 PASS |

独立 probe 已运行，路径和实际输出摘要见 R1。没有用测试中的 synthetic approval 作为真实人类批准，也没有把 synthetic reviewer fixture 作为真实 subAgent 派发证据。

## 局限

- 未运行完整 runner 全量测试、所有 runtime/真实模型前向场景、P43 全部对抗变体或真实产品验收；结果均不得从这 41 个确定性测试外推。
- 未向用户索取或制造实际 BUG 目标确认；本次任务是只读审查，测试夹具内所有授权均 synthetic。
- 未检查给定基线/候选之外的真实安装目录、仓库或生产环境。
- R1 的证实部分是文本规则不能一致判定上述交叉场景，以及 CLI 对分类的不同结果；没有声称已经观察到真实模型错误暂停/绕过。
