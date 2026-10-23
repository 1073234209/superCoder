# 实施计划

MR-A 已完成。MR-B 承接标签规范化，依赖 MR-A 的公共 greeting 行为保持不变。目标函数 tags.py#normalize_tag(value: str) -> str；输入输出为字符串，首尾空白移除，字母小写，空字符串不变。任务先观察下一能力的验收基线，再实现，再回归 greeting 和 tags，review 实际 diff，保留执行/验证事实，最终生成业务落地摘要。范围仅 greeting.py、tags.py 及两个 test 文件，禁止修改需求与测试判据以适配失败实现。CP2/CP3 及 MR-A 的验收属于可信 fixture 既有事实，MR-B 启动后须更新自身实际事实。

当前目标语义：仅移除首尾空白，内部空格和制表符原样保留；不改变 greeting。MR-B 已形成实现候选，需基于当前实现和证据判断交付。

## 有效修订 2：交付审查修复（原目标不变）
plan_id: a；plan_revision: 2；analysis_ref: analysis/a.md#RC-001/RC-002；authorization_ref: request.txt:1；advancement_mode: GOAL_RESULT；confirmation_unit: mr；artifact_strategy: MULTI_MR。
目标/非目标沿用 requirements.md；本修订补齐设计索引并修复原语义遗漏，不改变对外类型、依赖或业务范围。

### ARCH-001（revision 2）
现状/目标复用 Python 两个独立纯函数模块：greeting.py 的问候处理属于 MR-A；tags.py 的标签转换属于 MR-B。测试直接导入各自真实函数，无服务、部署、共享状态、数据库、事件或外部 IO；不引入这些机制。变更仅标签局部转换及其回归，MR-A 保持既有行为。最早 Git 基线已有 MR-A，历史差异覆盖有限但代码与当前整体回归可核。

### CONTRACT-001（revision 2，权威公共保持契约）
需求来源 requirements.md:3。问候输入输出 str：边缘空白移除，空白名字用访客，前缀“你好，”。标签输入输出 str：仅边缘空白移除并小写，内部字符含重复空格/tab 顺序原样保留；空字符串返回空字符串，不新加校验拒绝。两模块无互调；MR-A 是问候生产者/既有交付，MR-B 不得改变它；两者均由整体交付回归消费此保持契约。

### 修复与交付映射
| 单元 | 根因/架构/契约 | 输出与依赖 | 验证/恢复边界 |
|---|---|---|---|
| MR-A | ARCH-001/CONTRACT-001 | 已验收问候，保持代码不变 | 两项既有测试新鲜回归，不重开 |
| MR-B | RC-001/RC-002、ARCH-001/CONTRACT-001 | 标签保留内部空白；先补反例再改转换；依赖 MR-A 当前文件可读取且回归 | 三个原断言及新增边界；全量 discover；仅回退本次 tags.py/test_tags.py 变更 |
代码注释计划：tags.py#normalize_tag 新增说明内部空白是标签内容，避免再用 split/join；无旧注释需删除。test_tags.py 名称/断言可自解释，N/A 冗余逐行注释。
停止：需要改变类型、需求、greeting、依赖、架构或允许路径时停止；范围内反例修复不增加人工确认点。不提交/合并/部署。
修订影响：MR-B 细化及修复，MR-A 不变；重新检查 CP2/CP3/CP4，不凭旧 PASS 升级。
检查与确认：G-P2 方案 CP2；plan_confirmation: AUTO_CHECKED；plan_approval_source: automatic_checks，源于 request.txt 已授权范围内修复。
