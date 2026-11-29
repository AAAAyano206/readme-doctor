# Changelog

## v0.1.1 — 2026-11-29

- 新增可复用工作流 `.github/workflows/readme-check.yml`：`on: workflow_call`，输入 `min-score` / `python-version`，其他仓库一行引用即可

## v0.1.0 — 2026-11-29

第一个版本。

- 12 项静态检查：结构、小节、代码块、徽章、截图、许可证、本地链接、TODO 占位
- 加权 0–100 分，`--min-score` 可做 CI 门禁
- `--json` 输出完整报告，`--badges owner/repo` 生成徽章片段
