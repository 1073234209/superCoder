# 状态与恢复正文分工

STANDARD / CONTROLLED 创建、回写或收敛六份状态/恢复文件时读取。状态权威和 epoch 转换仍由 state-automation 定义；本协议只约束正文职责，不新增状态机或人工 Gate。

## 一项事实一个正文来源

| 文件 | 保存什么 | 通过引用消费什么 |
|---|---|---|
| gates.md | 唯一当前 Gate 摘要；按时间保留决策历史、失败和允许动作 | review、analysis、validation 的依据 |
| coder-current-task.md | 当前执行输入、来源链、路径守卫、授权与停止条件 | Gate、任务索引、进度和证据 |
| project-progress.md | 项目交付比例、MR 状态索引、后继依赖 | 当前执行契约和 Gate；不复制内部 Task 流水 |
| task-state.md | 当前 MR Task 状态、未完成项、最近 operation 与恢复点 | MR 详细任务卡、operations、validation |
| handoff.md | 第一恢复入口：应读哪些章节、从哪里恢复、下一允许动作 | 其余五文件；不再复述它们的表格 |
| context-summary.md | 影响继续工作的目标、非目标、不变量和关键 Decision | 原分析/设计/Decision；不复制状态或命令历史 |

机器块或兼容头部允许保留必要的 epoch/阶段/活动单元投影。投影不是六处手写事实源；正文不要再复制整份状态表、SHA 清单、验证计数或 Gate 过程。

## 回写和读取

- 当前摘要覆盖更新，不能把每次 G###/epoch/修复过程追加到恢复文件。历史决策只追加到 gates；真实操作和结果仍在 records/validation/reviews。
- 一份文件可以很短，但须有本职信息与可解析链接；不能六份只写“见 gates”，也不为凑篇幅复制其他文件。
- handoff 给出最短读取顺序和下一动作；先读当前摘要/活动契约，遇到具体问题再读相关 Gate 或 evidence，不默认遍历整部历史。
- Task 结束或送审前核输出全集/latest-owner、operation/execution、验证/review引用、Plan/Decision 和恢复点；不把全部缺链留到 CP5。旧账本缺证据可如实事后索引已有执行，不伪造新运行。
- 现有文件中“当前”与权威状态冲突时先修投影。普通排版/引用收敛不改变 epoch、状态、授权或 Gate 决策；实质变更走原转换协议。

## 收敛旧介质

先只读定位重复，区分当前、历史和独有事实。原 Gate 历史、FAIL、人工 Decision、守卫与来源引用不可删除；独有恢复内容保留到其权威来源或外部归档，并提供入口。未经授权的只读材料不能因协议要求被写回。

使用主技能 scripts/coder_recovery.py 的 inspect 检查跨文件重复。apply 只接收已复核的六份正文与六项原文件 SHA，保留头部/机器块和完整旧 Gate 正文，备份到项目外新目录；它不生成摘要、迁移状态或证明语义无损。示例：

```bash
python3 skills/superCoder/scripts/coder_recovery.py inspect --repo /workspace/app --artifact-root /workspace/ledger --project-id 20261013-example
python3 skills/superCoder/scripts/coder_recovery.py apply --repo /workspace/app --artifact-root /workspace/ledger --project-id 20261013-example --plan /tmp/recovery-plan.json --archive-dir /workspace/archives/20261013-example
```

plan 使用 schema_version=supercoder.recovery-consolidation/v1，expected_sha256 和 bodies 均以六个文件名为键；body 不含 frontmatter 或机器块。gates 的新正文必须包含完整旧正文，可放在明确标历史的折叠区；原证据绑定保留为历史，不把旧字节摘要冒称当前。

apply 与状态工具共享锁；中断出现 .recovery-transaction.json 时，先用同一参数运行 coder_recovery.py recover。检测外部变化保留现场，不覆盖；coder_state 不允许在未恢复时执行/推进。结构检查 PASS 不替代当前正文、链接和授权语义复核。
