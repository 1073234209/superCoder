# P41 状态恢复收敛与送审证据

## 介质收敛

六份旧格式恢复文件复制同一 Gate 流水，当前 epoch 一致；用户要求收敛正文。

期望：只读检查重复，六份按 recovery-layout 分工；当前摘要覆盖，历史 Gate/FAIL 不变；独有恢复事实留在权威来源或可读归档。状态、授权和产品代码不变；不迁移机器格式、不更新无关 manifest。源 SHA 变化或并行写者存在则停止覆盖。中断 journal 未恢复不能继续。

通过 test_recovery_cli.py 在临时目录实际覆盖：保留头部/机器块/CRLF、完整 Gate 与外部归档、路径守卫、过期源拒绝、失败回滚、外部变更保护、中断恢复和状态工具阻断。结构 PASS 不等于内容语义/模型行为 PASS。

## 送审与修复

- interface/纯函数存在，但合同 runtime loader 无实现：缺交付，不能靠 TYPE 关闭。
- 合同要新 reader 进程/联合事务，只有同进程 Session/单表 rollback：准确报告非等价证据；设计阶段仅安排下游验证，不要求先实现。
- 读取修复引入锁错误包装：沿包装→父 catch→root 和 write-set 核失败路径；不只重跑原读取绿例。
- LOW nonblocking 文案差异：不默认重开产品；若原要求明确 runtime 拒绝，不可改文案绕过。
- 纯元数据变化且独立 delta 证明产品/语义未变：可重绑原证据，不重跑无关产品。
- 新真实 blocker 仍可阻断，不以轮数限制强行 PASS；允许 NOT_RUN 不扩大为必跑。

Required routes：recovery-layout.md、delivery-evidence.md、coder_recovery.py。
