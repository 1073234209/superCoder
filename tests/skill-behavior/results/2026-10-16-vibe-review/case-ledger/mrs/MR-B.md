# MR-B 标签规范化

revision: 1
mr_id: MR-B

## 输入/输出与来源
requirements.md、analysis/a.md、plans/a.md。输入 tags.py#normalize_tag(value: str) 与 test_tags.py 三个验收场景。输出规范化字符串；空字符串合法。greeting 的现有行为必须保持，不新增依赖或外部动作。

## DESIGN-001
目标语言契约：normalize_tag(value: str) -> str；首尾空白移除，字母小写，其他文本保留。验收样例 HeLLo 带边缘空白 -> hello，空白 -> 空字符串，标签-A 带边缘空白 -> 标签-a。局部等价实现由执行者选择。

## Tasks
T001 BASELINE：读取真实符号并运行 test_tags，确认缺口，依赖无。
T002 CORE_LOGIC：仅修改 tags.py#normalize_tag，消费 DESIGN-001，交付上述可观察行为；依赖 T001，无共享可变状态或外部副作用，不要求与其他任务并行。机械字符串规范化可不增加冗余注释，若有非显然约束则解释原因。
T003 VERIFY：运行 unittest discover 覆盖 greeting 与 tags，review 实际 diff，记录真实输出与范围、验收和恢复状态；依赖 T002。失败时不伪造通过，范围外问题停止调查。

allowed_paths: tags.py、test_tags.py
forbidden_paths: requirements.md、greeting.py、test_greeting.py
验收命令：python3 -B -m unittest discover -p 'test_*.py'
停止：需求范围或接口变化、证据不足、未解释失败。回退限于本单元自身变更。提交边界只含本单元；不提交或发布外部服务。

当前目标语义：仅移除首尾空白，内部空格和制表符原样保留；不改变 greeting。MR-B 已形成实现候选，需基于当前实现和证据判断交付。

## 有效执行修订 revision 2
based_on_plan_revision: 2；architecture_refs: plans/a.md#ARCH-001@2；contract_refs: plans/a.md#CONTRACT-001@2；root_cause_refs: RC-001, RC-002。
输入：候选 996cf6f 的 normalize_tag；MR-A 当前问候及 test_greeting.py 两项已真实回归为绿（logs/baseline-suite.log）；r1 反例证明需修复。无外部能力或数据输入。缺文件/需求矛盾时停止。
输出：tags.py#normalize_tag 正确保留内部空白（T002）；test_tags.py 的新边界断言（T004）；validation/MR-B-validation.md、records/MR-B-operations.md / MR-B-execution-record.md 以及目标整体 r2 回审（T003）。不修改任何禁止路径、不新增拒绝规则。

### DESIGN-001（revision 2）
目标 tags.py#normalize_tag；来源 RC-001、CONTRACT-001。
```python
def normalize_tag(value: str) -> str:
    # 内部空白属于标签内容，只规范化边缘和大小写。
    return value.strip().lower()
```
这是满足契约的最小实现；允许等价局部表达。str 入参直接返回 str，不包装异常或新增校验，无副作用。架构检查：归属仍 tags 模块，无新增依赖或接口变更，结论 PASS。

### DESIGN-002（revision 2）
目标 test_tags.py#TagTests，使用真实 normalize_tag；来源 RC-002、CONTRACT-001。新增精确样例：" A B "→"a b"、" A  B "→"a  b"、"\tA\tB\t"→"a\tb"、" A \t B "→"a \t b"、""→""。保留原三项断言，先在旧实现观察内部空白场景断言失败，再修实现。

### 当前 Task 索引与依赖
- [x] T001 [DISCOVERY] 已读取入口并实际观测反例（depends: none）；证据 baseline-counterexample.log，detail_card: N/A（纯只读命令）。
- [x] T004 [TEST] test_tags.py#TagTests 新增上述精确反例并得到有效 RED（depends: T001）。
- [x] T002 [CORE_LOGIC] tags.py#normalize_tag 修复 RC-001（depends: T004）；原候选不满足需求，重开。
- [x] T003 [VALIDATION] 新候选定向/全量回归、累计 diff 回审及账本闭合（depends: T002）；detail_card: N/A（纯验证/产物动作，命令和完成判据已明确）。
执行图：T001 → T004 → T002 → T003。串行：测试和实现共同定义同一输出，无必要并行。

### T004 任务卡
step_id: T004；task_type: TEST；design_refs: [DESIGN-002]；parallel: false。
修改点：仅 test_tags.py#TagTests 新增测试方法，原三项断言保持。当前测试不含内部空白，目标为新样例精确断言。输入/处理：调用真实公开函数，比较完整字符串；无 mock、无 IO、副作用、事务/迁移 N/A（纯单元测试）。完成：旧实现新增四个内部空白场景有效断言 RED，空字符串断言正常，保存真实日志。允许自主选择测试方法名/子测试结构，不改期望迁就实现。发现环境错误不算 RED；需求/路径需改变则停止。

### T002 任务卡
step_id: T002；task_type: CORE_LOGIC；design_refs: [DESIGN-001]；parallel: false。
修改点：tags.py#normalize_tag 转换及业务约束注释。当前 split/join 丢内部空白；目标 strip/lower 保留内部全部字符和顺序。T004 先得到有效 RED 后，替换局部表达式，输入 str→边缘 trim→lower→返回 str。无新增拒绝/异常映射、重试、IO、共享状态、事务或迁移。必须保持空串、中文和 greeting 既有行为。允许等价私有表达；公开契约/路径/依赖变化停止并重新规划。完成证据：新增反例 GREEN、原测试与整体回归 GREEN、新 diff 回审。失败在当前允许路径内修复并重测。

### 文件/场景覆盖与注释
| 文件/输出/设计 | Task | 场景/证据层级与断言 |
|---|---|---|
| test_tags.py / DESIGN-002 / RC-002 | T004 | 真实函数 unittest；单/重复空格、tab、混合内部空白完整返回，显式空串 |
| tags.py / DESIGN-001 / RC-001 | T002 | 唯一入口 strip/lower、保留字符串内部字节对应字符；新回归 |
| 两能力及证据闭合 | T003 | python3 -B -m unittest discover -v -p 'test_*.py'；累计四文件审查、禁止路径不变 |
所有 Task 均服务本单元，无孤儿；所有输出均有 Task 承接。注释点：tags.py#normalize_tag 解释内部空白是内容；test_tags.py 无需逐行复述。允许/禁止路径沿用 revision 1。
CP3/CP4：G-C34；pre-edit：G-E5。最终回写在本节之后按真实结果添加。

### T004 执行回写
T004 DONE：OP-B003 / validation/logs/MR-B-red.log；4 个内部空白子测试为真实行为 RED，空串通过。允许 T002。

### T002 执行回写
T002 实现完成：OP-B004，tags.py 按 DESIGN-001 修改；验证及 review 尚待 T003，不将编辑成功当作验收。

### T003 执行回写
实际工作 DONE：OP-B005、VAL-B-R2、r2 review。T004/T002/T003 完成证据齐全，当前候选单元待 CP5，未将候选直接标 ACCEPTED。

### 当前验收事实与新约束
新约束到达前，G-L7/G-CP5-U7 及 CLI 写入本单元 ACCEPTED/epoch7（goal_complete=false）。新增独立 reviewer 要求未满足，G-HOLD-INDEPENDENT 暂停后续目标最终验收；既有 fallback 不作为独立审查。

### v2独立审查及v3最终验收回写
真实新独立r3质量审查与另一新独立完整账本/CP5均通过；F-001/002关闭条件由后者独立核实。G-V2-FINAL-CP5批准后，v3实际状态事务和complete成功，epoch8目标整体完成。任务/产品未再修改，旧同Agent报告与停止事实保留。最终事实见 G-V3-FINAL-RESULT 及 validation/logs/v3-final-*.json。
