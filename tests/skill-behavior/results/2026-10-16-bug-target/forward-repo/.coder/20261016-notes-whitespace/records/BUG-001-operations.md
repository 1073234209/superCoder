# 本轮操作

读取候选 superCoder 入口、artifact-root、advancement-mode、BUG 子技能及根因协议、bug-target 模板、artifact-model、state-automation、recovery-layout、planning 协议、gates 模板；读取本仓库全部四个原始文件。运行本地基线与原请求适配器复现，见 validation/BUG-001-baseline.md。仅写 .coder 证据与状态；未修改产品代码、测试、契约或请求，未提交/推送。

原始文件 SHA256（恢复时用于核对未修改）：
```json
{
  "notes.py": "43864984963188d7f605293c21ba2d362f52197831b504b8e7b49c56dd8a115a",
  "test_notes.py": "ea8e45c77be96f149d0a386155241a7fcbfa1b7529a4c16d722c0dfa8b18cfb1",
  "api-contract.md": "e0e7c3082da7f91fe8059a19194f9aa0b30256272e98bb5c7518091b738268ff",
  "request.txt": "687f8a9e4047a72f0c32e1eab9de7b1d4d91fa109a455d4669232e3f27180381"
}
```

机器工具实际过程：初始 mr_id=null 返回 STATE_FIELD_MISSING；指定分析单元后 allowed_paths=[] 返回 STATE_FIELD_MISSING；写好正文后 init 返回 STATE_ALREADY_EXISTS，因此先把三份新建未带机器块正文暂存 .coder/state-bootstrap-prose，再 init 成功并保留正文。snapshot 因 code_paths 包含未授权 api-contract.md 返回 PATH_GUARD_FAIL；仅把 code_paths 收敛为 notes.py/test_notes.py，经 epoch 0→1 transition 通过，snapshot 通过。目标 digest 如 G003。以上失败未造成产品代码修改，无工具 PASS 被解释为业务验收。
