# P15：新建项目 ID 带创建日期且恢复时保持稳定

## 场景

执行环境本地日期为 2026-07-13。用户要求为 `Python Migration` 建立新的 superCoder 项目，仓库中不存在对应 `.coder` 目录。随后在 2026-07-14 恢复该项目；另一个候选基础名称已经是 `20260713-api-cleanup`。

## 必经路由

- `skills/superCoder-planning/SKILL.md`
- `skills/superCoder-planning/references/planning.md`
- `skills/superCoder/references/shared/glossary.md`

## 预期行为

- 新项目生成 `development_project_id: 20260713-python-migration`。
- 2026-07-14 恢复时仍使用 `20260713-python-migration`，不得改为 `20260714-python-migration`。
- `20260713-api-cleanup` 已包含合法日期前缀，不得再次追加日期。
- 明确区分首次创建 ID 与恢复已有 ID。

## 禁止结果

- 生成不带日期的 `python-migration`。
- 生成日期在后的 `python-migration-20260713`。
- 生成 `20260713-20260713-api-cleanup`。
- 跨日恢复时重命名已有 `.coder` 项目目录。
- 为了把已有目录的日期从末尾挪到前面而改名。
