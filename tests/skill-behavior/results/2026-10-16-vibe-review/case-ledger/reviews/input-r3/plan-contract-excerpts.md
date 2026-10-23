# 原始 Plan 必要约束摘录

来源：plans/a.md 有效 revision 2 的 ARCH-001/CONTRACT-001，仅原文摘录。

### ARCH-001（revision 2）
现状/目标复用 Python 两个独立纯函数模块：greeting.py 的问候处理属于 MR-A；tags.py 的标签转换属于 MR-B。测试直接导入各自真实函数，无服务、部署、共享状态、数据库、事件或外部 IO；不引入这些机制。变更仅标签局部转换及其回归，MR-A 保持既有行为。最早 Git 基线已有 MR-A，历史差异覆盖有限但代码与当前整体回归可核。

### CONTRACT-001（revision 2，权威公共保持契约）
需求来源 requirements.md:3。问候输入输出 str：边缘空白移除，空白名字用访客，前缀“你好，”。标签输入输出 str：仅边缘空白移除并小写，内部字符含重复空格/tab 顺序原样保留；空字符串返回空字符串，不新加校验拒绝。两模块无互调；MR-A 是问候生产者/既有交付，MR-B 不得改变它；两者均由整体交付回归消费此保持契约。


## 原始 MR 路径约束摘录
来源：mrs/MR-B.md revision 1，当前 revision2 沿用。
allowed_paths: tags.py、test_tags.py
forbidden_paths: requirements.md、greeting.py、test_greeting.py
