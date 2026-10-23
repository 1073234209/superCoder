# 需求交付 Vibe Coding Code Review 报告

实际执行需求整体审查后生成；保留真实范围、发现与证据，无 findings 也不省略范围与局限。使用说明见 `skills/superCoder-review/references/vibe-coding-review.md`。不涉及的检查说明原因，不复制完整日志。

## 候选与范围

- review_id / revision / 审查时间：
- profile：VIBE_CODING；scope：requirement
- 项目/目标、需求来源、Plan revision、MR 集合：
- 实施基线及当前候选（commit 或文件摘要）：
- scope_paths（累计源码、测试、配置/Schema/migration、相关依赖；含删除文件）：
- 实际 engine、reviewer、原始 native 输出/调用引用或 fallback 原因：
- 独立 subAgent 的 agent_id、implementer_id、dispatch_ref、context_mode=fork_none；提供给它的原始上下文清单及候选摘要：
- 回审时的新 subAgent ID、原 findings/关闭条件、当前修复 diff/验证引用（不继承实现对话）：
- 已检查/排除/未覆盖范围与证据限制：

## Findings（严重度排序）

| ID | 严重度/类别 | 位置与证据 | 影响/来源/关闭条件 | 责任 MR/Task | 状态 |
|---|---|---|---|---|---|

没有发现时明确“未发现阻断问题”，不要创建空 finding。确定缺陷与开放问题/观察项分开。

## 实际检查与反例

- 需求/Plan/MR 到实际功能与跨 MR 接线：
- 真实 API/依赖、边界/错误/权限/数据/兼容等适用检查：
- 测试发现、真实分支/失败窗口、关键反例及证据：
- 未运行项、原因、是否阻断：

## 修复、验证与复核

| Finding | 修复 operation/Task/候选 | 实际验证命令、结果与证据 | Reviewer 回审与关闭依据 |
|---|---|---|---|

若无修复，写明原因。旧候选的失败与旧 finding 保留；新候选引用前一 revision 和失效/复用证据范围。

## 结论与账本引用

- decision：PASS / CONDITIONAL_PASS / FAIL
- open_blocker_count / open_required_fix_count：
- 剩余观察/延期/范围外事项及责任、必要风险接受引用：
- Gate、execution/operations、validation 引用：
- 允许动作与下一步：

只有当前候选必修项关闭、阻断为零且必要验证有效时可记录 PASS。此报告提供质量证据，最终目标完成由 Ledger Audit/适用 CP5 与推进协议共同判断。
