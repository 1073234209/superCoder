# 可执行账本状态检查

新任务使用 `skills/superCoder/scripts/coder_state.py` 初始化、检查和转换状态。它只使用 Python 标准库，读取 artifact-root 协议解析后的目录；每个命令传同一个 `--repo`、`--artifact-root`（配置了替代目录时）和 `--project-id`。

## 状态与权威

机器状态保存在 Markdown 中唯一的 `<!-- sc:state -->` / `<!-- /sc:state -->` JSON 块。STANDARD / CONTROLLED 的 gates.md 是状态权威，current-task/progress 的同一块由脚本更新为可重建投影；LIGHT 只有 light-task.md。正文继续按原有职责保存分析、实施、review 和验证，不将它们复制进 JSON。

所有快照字段必须一致，不能把三份 JSON 当作三处手写事实。上下文/交接摘要只引用 epoch、活动单元和下一动作。正文中旧字段或表格若与机器块矛盾，先修正摘要，不以旧文字升级阶段。

初始 JSON 的 LIGHT 示例（保存到临时 state-input.json，不是新增永久账本）：

```json
{
  "schema_version": "supercoder.state/v1",
  "development_project_id": "20261012-example",
  "mr_id": "TASK-1",
  "risk_mode": "LIGHT",
  "stage": "RUNNING",
  "stage_epoch": 0,
  "advancement_mode": "STAGED_CHECK",
  "confirmation_unit": "mr",
  "execution_mode": "single_mr",
  "execution_wait_state": "NONE",
  "authorization_ref": "user-message:current-task",
  "goal_complete": false,
  "allowed_paths": ["app.py"],
  "forbidden_paths": [],
  "code_paths": ["app.py"],
  "analysis_gate": "PASSED",
  "analysis_state": "ANALYSIS_READY",
  "blocking_question_count": 0,
  "unresolved_semantic_decision_count": 0,
  "unsupported_negative_constraint_count": 0
}
```

字段必须来自实际调查、授权和 Gate，不从示例复制 PASS。STANDARD / CONTROLLED 还记录 `artifact_strategy`、`plan_confirmation`、`source_chain: {analysis,plan,mr}`（路径相对项目账本目录）、`checkpoints: {CP2,CP3,CP4,CP5}`，并保留 handoff/context/task-state 等必需文件。SINGLE_MR_PLAN 的 mr 与 plan 指向同一 Plan，不要求独立 MR。

新建项目的 `development_project_id` 必须匹配 `YYYYMMDD-<base-name>`。`init` 遇到日期不在最前的新 ID（如 `slug-20261020`）返回 `PROJECT_ID_DATE_ORDER`，不创建目录。已经存在的旧目录仍可读取和继续，不在 check/transition 时因历史命名失败。

## 执行命令

```bash
python3 skills/superCoder/scripts/coder_state.py init --repo /workspace/app --project-id 20261012-example --input /tmp/state-input.json
python3 skills/superCoder/scripts/coder_state.py check --repo /workspace/app --project-id 20261012-example --action edit --path app.py
python3 skills/superCoder/scripts/coder_state.py snapshot --repo /workspace/app --project-id 20261012-example --evidence validation/task.md --evidence reviews/task.md
python3 skills/superCoder/scripts/coder_state.py transition --repo /workspace/app --project-id 20261012-example --expected-epoch 0 --input /tmp/next-state.json
python3 skills/superCoder/scripts/coder_state.py check --repo /workspace/app --project-id 20261012-example --action complete
```

- `init` 只初始化不存在的机器状态文件，不覆盖已有账本。它不批准代码修改，仍需 edit guard。
- `check --action read` 比对当前状态投影；`edit` 额外检查阶段、分析计数、模式/来源链、CP 和每个待编辑路径，未声明 code_paths 的新路径先更新契约。
- `snapshot` 对明确的 code_paths 及现有证据文件计算摘要。code_paths 是本单元读写/验证所依赖的具体源码、配置和测试文件，不是 glob；修改相关文件集前先更新契约。所有路径均有 root/symlink 守卫。
- 单元 code_digest 与整体 delivery_code_digest 共享文件身份算法：普通文件绑定声明路径/内容，symlink 额外绑定逐跳原始链接和最终目标，不能只在目标最终验收发现变化而让非最终单元复用旧 review/validation。
- 验收前记录 `review: {path,result:PASS,code_digest,evidence_digest}` 与 `validation: {path,result:PASSED,command,code_digest,evidence_digest}`。先执行真实 review/命令并落盘，再运行 snapshot 绑定当前内容，不能自行编造 digest 或结果。LIGHT 两个 path 均可指向 light-task.md，摘要计算排除机器块，修改状态不会使证据自我失效。
- 所有单元 review 和整体 delivery_review 还记录 `reviewer: {kind:subagent,agent_id,implementer_id,context_mode:fork_none,dispatch_ref}`，身份真实且不同、派发/原始返回可核实。每轮新 subAgent，只给必要原始上下文，不继承实现对话；没有 subAgent 不自审放行，缺失声明返回 DELIVERY_REVIEW_ISOLATION_REQUIRED。CLI 不证明身份或派发真实，须核工具证据。
- `complete` 检查当前源码与证据摘要、新鲜 review/validation 和适用 CP5。`goal_complete: true` 只允许在 ACCEPTED 阶段，且不得有 next_unit；STANDARD / CONTROLLED 还须有最终业务摘要。init 声明任何 ACCEPTED（含非最终单元）都须通过 complete guard，不能通过初始化或非 ACCEPTED 转换跳过审查。当前单元 ACCEPTED 不自动意味着 goal_complete。
- 目标完成还必须有 `delivery_review: {profile:VIBE_CODING,scope:requirement,scope_paths:[精确相对路径],path,result:PASS,code_digest,evidence_digest,open_blocker_count:0,open_required_fix_count:0}`。scope_paths 包含目标各 MR 累计变更及实际依赖，至少覆盖当前 code_paths；该只读审查范围不扩大 allowed_paths。STANDARD / CONTROLLED 的 path 为 reviews/*.md，LIGHT 为 light-task.md。缺失/未关闭返回 DELIVERY_REVIEW_REQUIRED / DELIVERY_REVIEW_OPEN，摘要变更返回既有 stale 错误。
- 实际整体审查并落盘后执行 `snapshot --delivery-path app.py --delivery-path earlier-mr.py --evidence reviews/delivery-r1.md`（重复传每个范围路径），用返回的 delivery_code_digest 和 evidence_digests 绑定该候选。目录、越界路径（包括逃逸 symlink）、Git 和账本路径不允许；仓库内 symlink 同时绑定逐跳 readlink/中间链接与最终解析目标身份，删除文件以缺失状态参与摘要。正式报告核归一化后仍在 reviews 内，不允许 .. 或指向 validation 的别名。旧账本仍可只读；新的单元验收/下一启动须补实际独立审查，目标完成还须补整体报告，不自动制造 PASS/覆盖历史。单元 review 字段与整体 delivery_review 各有职责。
- `start-next` 额外检查连续项目范围和 `next_unit: {unit_id,contract_revision,contract_path,cp4,dependency_evidence}`。dependency_evidence 明确为列表，每条使用 `{path,result:PASS,evidence_digest}` 绑定已核实的上游输出/记录；无依赖时为空列表。STAGED_CHECK 还要求 next_unit_approval 精确绑定当前 revision 的显式人工回答；GOAL_RESULT 不索要重复批准。
- `transition` 输入完整下一快照，使用 expected-epoch 比较并交换，epoch 只加 1。变更活动单元先检查旧单元的 start-next，RUNNING/ACCEPTED 的新状态分别重新运行 edit/complete。人工启动确认只消费一次。

## BUG 目标人工确认绑定

新 BUG / 回归 / hotfix / 事故账本必须声明 `task_kind: BUG | REGRESSION | HOTFIX | INCIDENT`，不能省略分类以绕过检查；CLI 不从自然语言或 diff 自动判断是否 BUG。按 BUG 根因协议调查并使用 bug-target 模板保存唯一目标快照，再展示并取得当前目标的显式人工确认。目标未确认可处于 ANALYZING/READY 等准备阶段；`bug_target.confirmation.state: PENDING` 表达例行目标待确认，不新增 execution_wait_state，也不伪造业务 Blocking Question。

确认后记录以下结构；示意值不是有效授权，来源必须是实际人工回答：

```json
{
  "task_kind": "BUG",
  "bug_target": {
    "id": "BUG-001",
    "revision": 1,
    "path": "analysis/BUG-001-target-r1.md",
    "evidence_digest": "<target digest from snapshot>",
    "confirmation": {
      "state": "CONFIRMED",
      "source": "EXPLICIT_HUMAN_ANSWER",
      "target_id": "BUG-001",
      "target_revision": 1,
      "target_digest": "<same target digest>",
      "decision_path": "decisions/D-BUG-001-target-r1.md",
      "decision_digest": "<decision digest from snapshot>",
      "answer_ref": "<actual human message explicitly approving displayed target>",
      "actor": "<actual human identity>",
      "confirmed_at": "<actual timestamp>"
    }
  }
}
```

目标正文不含动态确认状态或根因推断，确认 Decision 不写回目标正文。用 `snapshot --evidence analysis/BUG-001-target-r1.md --evidence decisions/D-BUG-001-target-r1.md` 计算两份正文摘要。目标必须真实位于 analysis 下，Decision 位于 decisions 下，均为非空 Markdown；不能以状态文件或路径别名冒充。恢复/计划/执行只引用目标正文，不复制成多个权威版本。

两种模式的 edit/complete/start-next、进入 RUNNING/VERIFYING/ACCEPTED 的转换，以及这些执行阶段的 init 都核确认。缺失返回 BUG_TARGET_CONFIRMATION_REQUIRED，目标/Decision 摘要或批准的 ID/revision 不匹配返回 BUG_TARGET_STALE；失败不写机器状态。只读旧 BUG 账本仍可进行，但继续修改或验收须补当前真实目标确认。已标记 BUG 的账本不得通过 transition 同时删除 task_kind/bug_target 解除此义务。

BUG 的 review、validation 及最终 delivery_review 额外记录 `bug_target_digest`，值为实际审查/验证时的当前目标正文摘要。目标修订后即使代码未变，旧目标证据也不能用于验收或启动下一单元；必须核受影响内容并取得新证据，不能只重写摘要制造 PASS。仅根因分析或等价实现变化而目标未变时，不重复确认目标，代码变化仍按现有规则使相关验证失效。已确认不改的入口被新证据击中，或入口绑定写入目标正文后，目标摘要变化，旧确认不能继续用于修改。

CLI 验证绑定结构和内容一致性，不证明回答真实、目标正文完整或代码满足业务目标；Checkpoint、独立 subAgent review 和真实验收还须核原始输入 → 人工确认目标 → 根因/修复 → 业务断言。

## BUG 修复方案确认

BUG 修改产品代码前，除目标确认外，还要有独立根因文件和当前方案的显式确认。`source_chain.analysis` 必须是 `analysis/*.md`，且不得与目标快照或 Plan 为同一路径。`plan_confirmation` 必须为 `CONFIRMED`，`plan_approval_source` 不得为 `automatic_checks`。`GOAL_RESULT` 对非 BUG 任务仍可使用 `AUTO_CHECKED`。

```json
{
  "plan_confirmation": "CONFIRMED",
  "plan_approval_source": "human",
  "fix_plan": {
    "id": "PLAN-001",
    "revision": 1,
    "path": "plans/PLAN-001.md",
    "evidence_digest": "<plan digest from snapshot>",
    "root_cause_ref": "analysis/BUG-001.md",
    "confirmation": {
      "state": "CONFIRMED",
      "source": "EXPLICIT_HUMAN_ANSWER",
      "plan_id": "PLAN-001",
      "plan_revision": 1,
      "plan_digest": "<same plan digest>",
      "decision_path": "decisions/D-PLAN-001-r1.md",
      "decision_digest": "<decision digest from snapshot>",
      "answer_ref": "<actual human message explicitly approving the displayed fix plan>",
      "actor": "<actual human identity>",
      "confirmed_at": "<actual timestamp>"
    }
  }
}
```

`fix_plan.path` 必须等于 `source_chain.plan`，`root_cause_ref` 必须等于 `source_chain.analysis`。用 snapshot 计算 Plan 与 Decision 正文摘要。缺确认返回 `PLAN_CONFIRMATION_REQUIRED`，方案或 Decision 变化返回 `PLAN_CONFIRMATION_STALE`，根因文件缺失、为空或与目标/方案混用返回 `ROOT_CAUSE_REQUIRED`。edit、complete、start-next，以及进入 RUNNING / VERIFYING / ACCEPTED 的 init 和相应 transition 都执行该检查。只读调查不受影响。CLI 不证明回答真实或方案确实消除故障。

## 中断与并发

状态/恢复正文的职责见 `recovery-layout.md`。正文收敛使用 coder_recovery.py，保留当前 frontmatter/机器块，不用 transition 制造阶段升级；其 .recovery-transaction.json 未恢复时 coder_state 同样返回 STATE_TRANSACTION_PENDING。普通状态转换继续使用下述原协议。

同一项目通过 `.state.lock` 串行写入。每个文件以临时文件替换；三文件整体不是文件系统级原子事务，因此先保存临时 `.state-transaction.json`，成功后删除。正常失败回滚自身写入；异常中断保留 journal，所有 check/transition 停止为 STATE_TRANSACTION_PENDING。

```bash
python3 skills/superCoder/scripts/coder_state.py recover --repo /workspace/app --project-id 20261012-example
```

recover 只向前重放已记录的转换，回读一致后才允许继续。活跃写者的锁不被抢占；外部改动若与 journal 的旧/新内容均不符，保留现场并返回 STATE_RECOVERY_CONFLICT，不覆盖未知写入。

## 兼容与检查范围

既有无机器块的账本返回 STATE_FORMAT_UNSUPPORTED；继续使用原 ledger-audit 做有界人工/模型核对，不声称 CLI 已通过。迁移只在当前任务明确要求时进行，不调用 init 覆盖旧文件；LIGHT 升级时把原轻量记录归档到 analysis 并引用，再初始化完整状态。

CLI 检查结构、路径、状态和内容绑定，不证明用户回答真实、命令确实执行、review 正确或验收覆盖充分。协议仍要求真实工具输出、来源和独立 review；模型行为测试验证是否实际遵守。机器 PASS 不替代这些证据。
