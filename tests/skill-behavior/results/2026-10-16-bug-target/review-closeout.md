# BUG 目标确认变更独立关闭复审

## Findings 与结论

**R1（原 P2）CLOSED。限定本次关闭复审范围，未发现新 blocker；当前冻结 candidate-v4 可通过本项复审。** 这不是完整项目 CP5、真实模型行为或产品验收通过声明。

Reviewer：`/root/bug_target_review_closeout`，全新隔离上下文，只读审查，不参与实现，不递归派发。采用候选内 superCoder-review 的 review.md / vibe-coding-review.md；本对象是技能协议与 CLI/测试变更，不是项目 ANALYSIS/PLAN/MR/验收产物，因此不套用项目专项 Checkpoint checklist，不替父执行者作 Ledger Audit 或最终交付裁决。

最初受理 candidate-v3；随后收到父组织者指令切换到冻结 candidate-v4，独立比较确认 v3→v4 只有 `skills/superCoder-bug-root-cause/references/bug-root-cause.md` 增加一段，其余文件相同。v4 内容身份：按排序相对路径、NUL、文件字节、NUL 累计计算 SHA256 为 `afb3323da3efd3c46094f214d19e4014bca2afb7001f1fa4b97f5004168ccb3c`。本报告未修改 before 或任何 candidate。

## 原 R1 关闭条件核对

| 原关闭条件 | 当前独立证据与判断 |
|---|---|
| 可操作地区分既有功能验收返工和独立故障目标 | 根因协议 `:15` 明确：恢复普通功能当前授权验收属于原功能质量返工；独立故障对象或业务结果、验收/保持条件、范围变化进入新建/修订目标流程；禁止重命名用户 BUG 或范围变化绕过确认。Review `vibe-coding-review.md:25` 使用相同边界，不再以“新发现 BUG”单独决定目标确认生命周期。满足。 |
| FEATURE 候选没有 BUG 目标时明确 task_kind / bug_target | 根因协议 `:17` 明确保留 FEATURE、不新建 bug_target；独立故障进入 BUG 链才声明相应 task_kind 并建立人工确认目标，不能把普通功能授权当作该目标批准。它为总括 BUG 入口和确认规则提供明确的适用边界。满足。 |
| 两模式独立 BUG 人工确认及范围内质量闭环均保留 | 根因协议 `:11-21` 保留两模式首次产品修复前的真实目标确认、待确认状态与独立阶段启动许可；`:17` 保留功能返工的根因、反例、修复/回归证据、pre-edit guard 和新隔离 Reviewer；`:64-76` 保留目标偏离、重新确认与真实业务回归。Review `:47-49` 的范围内自动返工与之相容。满足。 |
| 交叉场景覆盖 STAGED_CHECK / GOAL_RESULT，且不冒充真实人工行为 | P43 对抗变体明确两模式的 FEATURE 既有验收返工、已有目标内部纠正及独立故障/目标变化。`test_bug_target.py:184-193` 在两模式实际 CLI 中验证 FEATURE edit 允许、同一候选改为 BUG 且未确认则拒绝、拒绝后账本字节未变；同文件 `test_confirmed_target_allows_start_in_both_modes` 验证已绑定目标允许启动/edit，其他测试验证根因变更不重确认和目标变更使旧证据失效。满足静态协议与确定性门禁层面的关闭条件；真实模型对自然语言场景的分类未实测。 |

原复现中“保留中间空格”的 FEATURE 候选，当前已有唯一可操作路径：保持 FEATURE、不建专门 BUG 目标，按原契约返工/验证/新独立回审。发现独立故障则不能沿用该功能授权作为 BUG 目标确认。此前同一事实可被两种局部规则导向相反动作的歧义已消除。

## 相关机制与新增测试检查

- 已比较 before→候选的文件差异清单，阅读 `coder_state.py` 的全部本轮代码 diff，以及 is_bug / bug_document / guard_bug_target / guard_bug_evidence、guard 和 init/transition 接入。v1→v4 没有生产 CLI 代码修改。
- 人工目标确认绑定 ID、正整数 revision、目标正文摘要及独立 Decision 摘要；目标和 Decision 路径要求分别解析到 analysis / decisions 的非空 Markdown。编辑、验收、下一单元及进入执行阶段的路径均保留守卫，已标记 BUG 的 transition 不允许删除分类逃逸。相关确定性测试通过，未观察到这次修订引入绕过。
- 目标模板从原始输入/请求/异常/描述到有来源的业务结果、保持条件、范围和验收映射；目标偏离规则保留 diff，区分实现纠正与真实目标改变。上述机制与用户目标直接相关，没有为此次分类修订引入额外状态或运行依赖。
- 新增测试实际运行成功，不是无法收集或夹具失配。其证明力限于给定 task_kind 的 CLI 行为；测试不解析 review finding，不从自然语言判断“独立故障”或“当前功能原验收返工”。P43 是明确观察规范，不能因存在该文档就视为前向行为已运行。
- 新修订是协议分类澄清及交叉测试，无性能、收益或复杂度必要性主张；不需要贡献消融实验。已用原反例逐条核对规则并执行相关门禁测试。

## 实际验证

工作目录 `/private/tmp`，均使用 `PYTHONDONTWRITEBYTECODE=1 python3 -B`；测试自行在临时目录创建 fixture，不在候选写 pycache。共同命令形式：

```text
python3 -B -m unittest discover -s /private/tmp/supercoder-bug-target-20261016/candidate-v4/tests/skill-behavior/runner -p <file> -v
```

| 文件 | 实际结果 |
|---|---|
| test_bug_target.py | 13/13 PASS |
| test_state_cli.py | 13/13 PASS |
| test_delivery_review.py | 16/16 PASS |

v3 的 test_bug_target.py 亦曾实际执行 13/13 PASS；最终结论以上表对 v4 的重新执行为准。总计 v4 本次执行 42 个确定性测试。

## 授权真实性与覆盖局限

测试 `confirm()` 自行生成 synthetic target/Decision，`EXPLICIT_HUMAN_ANSWER`、actor、answer_ref 仅为 fixture 字段；PASS 只证明 CLI 检查这些声明的结构/摘要关系，**不证明真实人工展示或回答发生**。同理 fixture reviewer 字段不证明真实 subAgent 派发。本次 Reviewer 自身是真实隔离 subAgent，但并未执行示例产品 BUG 的人工确认或产品验收。

本次只读取授权的 before、candidate-v1、candidate-v3、candidate-v4 和原 review-v1.md；未读取实现聊天、forward 输入/仓库/输出、真实工作区或父验证摘要。未运行全 runner、P43 实际模型前向/所有对抗变体、全部 runtime 或真实业务接口。不把 42 个确定性测试外推为这些行为通过；这些边界不改变原 R1 作为协议分类歧义已关闭的结论。
