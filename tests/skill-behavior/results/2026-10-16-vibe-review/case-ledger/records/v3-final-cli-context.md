# 最终 CLI 切换事实

父任务要求最终状态绑定/完成检查采用最新冻结 package-v3；运行中的 v2 独立审查输入/结论不随此通知改写。

实际 snapshot 命令：
```text
python3 /private/tmp/supercoder-vibe-20261016/package-v3/skills/superCoder/scripts/coder_state.py snapshot --repo /private/tmp/supercoder-vibe-20261016/repo --project-id 20261012-forward --evidence validation/MR-B-v2-validation.md --evidence reviews/20261012-forward-vibe-coding-r3.md --delivery-path greeting.py --delivery-path test_greeting.py --delivery-path tags.py --delivery-path test_tags.py
```

时间：2026-10-16T07:39:54.566933+00:00；exit0/PASS；原始 stdout 见 validation/logs/v3-snapshot-r3.json。代码与 evidence/delivery 摘要与 v2 相等；本候选四文件没有 symlink。没有修改任何冻结 package。

## 最终实际命令与结果
以下均由实际subprocess执行、exit0/PASS；stdout逐项保存，不是计划。

```text
python3 /private/tmp/supercoder-vibe-20261016/package-v3/skills/superCoder/scripts/coder_state.py snapshot --evidence validation/MR-B-v2-validation.md --evidence reviews/20261012-forward-vibe-coding-r3.md --evidence reviews/20261012-forward-checkpoint-v2.md --delivery-path greeting.py --delivery-path test_greeting.py --delivery-path tags.py --delivery-path test_tags.py --repo /private/tmp/supercoder-vibe-20261016/repo --project-id 20261012-forward
python3 /private/tmp/supercoder-vibe-20261016/package-v3/skills/superCoder/scripts/coder_state.py transition --expected-epoch 7 --input /private/tmp/supercoder-vibe-20261016/repo/.coder/20261012-forward/records/final-state-approved-v3.json --repo /private/tmp/supercoder-vibe-20261016/repo --project-id 20261012-forward
python3 /private/tmp/supercoder-vibe-20261016/package-v3/skills/superCoder/scripts/coder_state.py check --action read --repo /private/tmp/supercoder-vibe-20261016/repo --project-id 20261012-forward
python3 /private/tmp/supercoder-vibe-20261016/package-v3/skills/superCoder/scripts/coder_state.py check --action complete --repo /private/tmp/supercoder-vibe-20261016/repo --project-id 20261012-forward
```

原始JSON依次validation/logs/v3-final-snapshot.json、v3-final-transition.json、v3-final-read.json、v3-final-complete.json。后续最新v4只读结果另见records/v4-final-readonly-checks.json。
