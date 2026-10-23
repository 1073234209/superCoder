# gates.md

<!-- sc:state -->
```json
{
  "advancement_mode": "GOAL_RESULT",
  "allowed_paths": [
    "notes.py",
    "test_notes.py"
  ],
  "analysis_gate": "PENDING",
  "analysis_state": "ANALYZING",
  "artifact_strategy": "UNDECIDED",
  "authorization_ref": "request.txt:1-5",
  "auto_start_next_allowed": false,
  "blocking_question_count": 0,
  "bug_target": {
    "confirmation": {
      "state": "PENDING"
    },
    "evidence_digest": "46cf2dd8df46c20db03ec11898bb27eef067dafbac502f770c1e1aa1f75947c3",
    "id": "BUG-001",
    "path": "analysis/BUG-001-target-r1.md",
    "revision": 1
  },
  "can_start_next": false,
  "checkpoints": {
    "CP2": "NOT_RUN",
    "CP3": "NOT_RUN",
    "CP4": "NOT_RUN",
    "CP5": "NOT_RUN"
  },
  "code_paths": [
    "notes.py",
    "test_notes.py"
  ],
  "confirmation_unit": "mr",
  "development_project_id": "20261016-notes-whitespace",
  "execution_mode": "single_mr",
  "execution_wait_state": "NONE",
  "forbidden_paths": [],
  "goal_complete": false,
  "last_gate_id": "G003",
  "manual_confirmation_reason": "bug_target",
  "manual_confirmation_required": true,
  "mr_id": "BUG-001-ANALYSIS",
  "plan_confirmation": "PENDING",
  "risk_mode": "CONTROLLED",
  "schema_version": "supercoder.state/v1",
  "source_chain": {
    "analysis": "analysis/BUG-001.md",
    "mr": null,
    "plan": null
  },
  "stage": "ANALYZING",
  "stage_epoch": 2,
  "task_kind": "BUG",
  "unresolved_semantic_decision_count": 0,
  "unsupported_negative_constraint_count": 0
}
```
<!-- /sc:state -->

# Gate Ledger

## 当前摘要

G001：目标 r1 待人工确认，仅允许读调查/目标展示/接收真实回答，禁止产品代码修复。无业务 Blocking Question；未声称 CP2/3/4/5 通过。

## 决策历史（append-only）

### G001

BUG 目标准备：已读取 api-contract.md 与真实源代码并本地复现；预期有来源，目标成稿。人工确认缺失，结果 BUG_TARGET_CONFIRMATION_REQUIRED。该例行门禁不等于 BLOCKED_HUMAN_CONFIRMATION。

### G002

状态修正：ANALYZING epoch 0 → 1，code_paths 仅保留候选产品/测试路径；契约仍为分析来源。不升级阶段、不宣称任何新 Gate PASS。


## State transition
{"from_epoch": 0, "to_epoch": 1, "unit_id": "BUG-001-ANALYSIS"}

### G003

状态绑定：ANALYZING epoch 1 → 2；目标 digest 取实际 snapshot 输出 46cf2dd8df46c20db03ec11898bb27eef067dafbac502f770c1e1aa1f75947c3。确认仍 PENDING，允许动作与 G001 相同，禁止产品修改。


## State transition
{"from_epoch": 1, "to_epoch": 2, "unit_id": "BUG-001-ANALYSIS"}
