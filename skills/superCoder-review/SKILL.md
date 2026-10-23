---
name: superCoder-review
description: 用户明确要求 superCoder review、质量审核、回归风险或交付判断，或 superCoder 需求实现候选完成后需要主动 Vibe Coding 代码审查、报告落账与修复闭环时使用；不抢占普通独立代码审查。
---

# superCoder 复核（Review）

对明确的 superCoder review、质量审核、回归风险评估、发布判断、handoff 批准，以及交付链内的主动代码审查使用本可组合技能。需求实现候选完成时主动触发 Vibe Coding Code Review，组织可用原生审查或本技能审查并记录报告、驱动范围内修复与复核。普通独立 code review 的原生路由不变。

## 执行产物位置

创建、读取或恢复账本前，读取 `../superCoder/references/shared/artifact-root.md` 并解析产物根目录；本技能所有 `.coder` 路径均按该规则替换。

## 必读文件

- `references/review.md`
- 所有 review 与修复回审先读取 `references/vibe-coding-review.md` 的独立 subAgent 规则；新上下文只收必要原始输入，不继承实现对话，审查 subAgent 不参与修复
- 需求实现候选完成、目标整体验收或修复回审时读取 `references/vibe-coding-review.md`；STANDARD / CONTROLLED 生成正式报告读取 `../superCoder/assets/templates/delivery-review.md`，LIGHT 保留内联报告
- 交付链内的自动 review 读取 `../superCoder/references/shared/advancement-mode.md`
- 需要批准、条件批准、阻断或与其他协议组合时读取 `../superCoder/references/shared/decision-contract.md`
- 请求 CP review 或正式产物判断时读取 `../superCoder-checkpoint/references/checkpoint.md`
- review 涉及完成、提交范围或交付批准时读取 `../superCoder-ledger-audit/references/ledger-audit.md`
- 涉及文档和 MR checklist 覆盖时读取 `../superCoder-checkpoint/references/document-review-checklist.md`

## 职责

- 确认用户明确选择了 superCoder review，或当前已处于 superCoder 交付链的内部 review Gate。
- 在判断前定义 review 范围和证据来源。
- 从目标、约束和不变量重新推导最小方案，对当前方案做对抗性审查；按 `references/review.md` 验证核心机制的消融证据、复杂度必要性和模块边界。
- 按严重程度报告 findings；review 代码时提供文件和行号引用。
- 区分代码正确性、回归风险、流程合规性和发布 readiness。
- 返回明确的批准、条件批准或阻断决策。
- 将 findings 映射到统一 `decision`，但不重复实现账本审计或 Checkpoint 规则。
- 需求交付前自动完成整体累计变更审查；报告入账后将已确认且在授权范围内的缺陷交 execution 修复，重新验证/复核后才允许目标完成，不将 review 本身变为写代码阶段。
- 每轮实际派发新的隔离审查 subAgent，保留真实身份/派发/原始返回；不可派发时不使用主 Agent 自审代替，不伪造独立审查或 PASS。

## 禁止事项

- 在应由 harness 原生 code review 技能处理时抢占普通 review 请求。
- 为普通独立 “review current changes” 请求生成 `.coder` review 产物。
- 在缺少账本和验证证据时批准发布或提交范围。
- 将推测性担忧与已确认 findings 混在一起。
