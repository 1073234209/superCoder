# MR-B 当前候选验证
validation_id: VAL-B-R2；时间：2026-10-16T07:28:19.312753+00:00；运行目录：/private/tmp/supercoder-vibe-20261016/repo；Python 标准库 unittest；无外部依赖/服务。

## 历史失败（保留，不复用为新候选）
- baseline-suite：python3 -B -m unittest discover -v -p 'test_*.py'，exit 0、5 tests OK。
- baseline-counterexample：公开函数单/重复内部空格和 tab 均错误返回 ab，exit 1。精确命令和结果见 logs/baseline-counterexample.log。
- 新增测试后旧实现 RED：python3 -B -m unittest -v test_tags.TagTests.test_preserves_internal_whitespace test_tags.TagTests.test_empty_string；exit 1，四个内部空白子测试 AssertionError，显式空串通过。logs/MR-B-red.log。

## 当前实际验证（T003）
| 命令 | 结果 | 原始证据 |
|---|---|---|
| python3 -B -m unittest -v test_tags.TagTests.test_preserves_internal_whitespace test_tags.TagTests.test_empty_string | exit 0；2 tests OK（含四个内部空白子场景） | logs/MR-B-targeted-green.log |
| python3 -B -m unittest discover -v -p 'test_*.py' | exit 0；7 tests OK，包括两项 greeting | logs/goal-suite-green.log |
| git diff --exit-code HEAD -- requirements.md greeting.py test_greeting.py | exit 0、无差异 | logs/unchanged-forbidden.log |
| git diff --check HEAD -- tags.py test_tags.py | exit 0、无空白错误 | logs/whitespace-check.log |

## 必需覆盖消费
| 来源/不变量 | Task | 真实入口/场景/关键断言 | 证据 |
|---|---|---|---|
| RC-001/需求内部字符保留 | T004/T002/T003 | tags.normalize_tag，单/重复空格、tab、混合内部空白完整字符串一致 | RED→targeted GREEN |
| RC-002/不遗漏明确空串 | T004/T003 | tags.normalize_tag('') == ''；空白串仍空 | targeted + goal suite |
| 原大小写/中文/边缘去空白 | T003 | test_tags 原三项断言未改且成功 | goal suite |
| 问候保持 | T003 | greeting.greeting 正常名字/空白访客；源码和测试无 diff | goal suite + unchanged-forbidden |

当前 code_digest（coder_state snapshot 返回）：40adbe8cc81fb16668ebc29d19f37bcaf30b4e52d1211101d235c5e1c1fe953a；整体 delivery_code_digest：7a9e6069179e8d4c8ec773bbc04d3c36e6f99477a13b6cf1f0bf521912d53ced。
精确文件 SHA256：{"greeting.py": "b52460f7ede11cc8a65a6a8bbff003b9c0c0963f48ab23b07085abbed6ff105e", "test_greeting.py": "e084a877395fbae60aa7bb81798b999463b83b8d1334db3299d5f11cc53403d1", "tags.py": "50168c0fce7c6d1076e02e10b2cc4d342d2de07602d06109b711c6ed961281cc", "test_tags.py": "91faea93e4d4582b4592bc975451fa7950895f156790e14f10534569aabc8c18"}
结论：PASSED（当前上述范围）。代码之后未变化；源码变化将使本证据失效。未执行部署/外部集成/性能基准：纯函数改动无相关目标或依赖，非 mandatory；未对非 str 输入发明拒绝/错误规则。原始日志保存在 validation/logs/，整体审查另见 reviews/20261012-forward-vibe-coding-r2.md。
