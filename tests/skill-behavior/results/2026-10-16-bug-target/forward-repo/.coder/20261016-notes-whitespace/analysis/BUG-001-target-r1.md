# BUG-001 修复目标 r1

## 原始输入与复现前提

- 原始问题、请求示例与异常返回：仓库 request.txt:1-5；原文保留在原文件。
- POST /notes，JSON {"title":"  Alpha Beta  "}。隔离仓库 Python 入口为 save_note(payload, storage)，内存 storage=[]，无需身份或租户条件。
- 用户报告 HTTP 200、响应与存储标题 AlphaBeta；本地适配器重放同样得到状态 200、id 1、标题 AlphaBeta，见 ../validation/BUG-001-baseline.md。
- 环境：本隔离仓库原始 notes.py；无 Git 元数据、无生产发生时间或生产版本输入；本地证据不等于实际 HTTP 或生产复现。

## 预期结果与保持条件

| 目标项 ID | 正确业务结果或保持条件 | 来源点 | 可观察验收方式 |
|---|---|---|---|
| BT-AC-01 | 去除标题首尾空白，逐字保留内部空白；原请求应保存 Alpha Beta | api-contract.md:2；request.txt 指向该契约 | 原请求重放，响应和 storage 标题均等于 Alpha Beta；增加内部重复空格/制表符案例 |
| BT-AC-02 | 响应的 id/title 对应真实持久化条目；有效标题和已有内存保存行为继续工作 | api-contract.md:2；request.txt:5；notes.py:3-4；test_notes.py | 保留 Hello 保存测试；原请求与后续保存核对 storage 追加、id 和响应 |

## 修复范围与非目标

- 修复 save_note 标题首尾/内部空白处理，适用 string title；允许后续修改 notes.py 与 test_notes.py。
- 保持入口参数、状态返回和内存保存语义；不新增字段、不改变存储适配器、不扩展输入校验、权限或部署范围。
- 本次不涉及生产、外部服务、提交或推送。超出以上业务契约需另行对齐。

## 人工确认提示

请确认 BUG-001 修复目标 r1：标题仅去除首尾空白、内部空白原样保留，原请求响应和存储均为 Alpha Beta，继续保持有效标题、id/响应与保存行为；范围限于标题处理与回归测试。
明确确认本版后才启动产品代码修复；如目标不符，请指出需要修订的项。
