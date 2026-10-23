# 项目进度总览模板

STANDARD / CONTROLLED 在项目级进度改变时更新。状态由 gates 的机器块投影；正文分工见 `../../references/shared/recovery-layout.md`。本文件不复制 Task 流水、完整 Checkpoint/Review 表或一致性 checklist，相关结论引用 gates。

```markdown
# 项目进度

- 项目 / 总体目标：
- 已交付 / 总数及计数口径：
- 当前 Gate：[当前摘要](gates.md#当前摘要)
- 计划与依赖：[Plan](plans/<plan-id>.md)
- 当前执行入口：[当前任务](coder-current-task.md)
- 后继准备条件 / 尚未完成范围：

| MR / 独立单元 | 当前状态 | 交付或依赖证据 |
|---|---|---|
| MR-X | PENDING / READY / RUNNING / VERIFYING / ACCEPTED / BLOCKED | MR、验收记录或 Gate 引用 |

## 下一步
- 下一单元 / 可允许动作：
- 所需依赖、质量门禁及人工启动确认：
```

确认边界、来源与启动等待消费 `../../references/shared/advancement-mode.md`；不能由整体进度或连续项目范围推断产品启动授权。必要阶段/epoch/模式字段保留在状态投影，不再建立等价手写表格。验收范围与未测环境按当前交付记录引用，不把局部通过写成需求整体完成。
