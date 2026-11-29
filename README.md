# readme-doctor

给 README 做体检：结构齐不齐、链接还活着吗、能不能拿去发版。

[![test](https://github.com/AAAAyano206/readme-doctor/actions/workflows/test.yml/badge.svg)](https://github.com/AAAAyano206/readme-doctor/actions/workflows/test.yml)
[![release](https://github.com/AAAAyano206/readme-doctor/actions/workflows/release.yml/badge.svg)](https://github.com/AAAAyano206/readme-doctor/actions/workflows/release.yml)

## 安装

```bash
pipx install git+https://github.com/AAAAyano206/readme-doctor
```

## 快速开始

```bash
readme-doctor                  # 检查当前目录
readme-doctor ./some-repo      # 检查别的仓库
readme-doctor README.md --json # 给 CI 用
readme-doctor --badges AAAAyano206/demo   # 生成徽章片段
```

输出长这样：

```
README 体检：.
  ✓ 找得到 README          README 存在
  ✓ 有一级标题             找到 # 标题
  ! 有截图                 0 张图片
  ✗ 本地链接都活着         缺失：docs/demo.gif
得分：82 / 100
```

低于 `--min-score`（默认 70）时退出码为 1，可以直接当 CI 门禁。

## 用法

单独看一个文件、接进 CI、或者批量扫一组仓库：

```bash
readme-doctor README.md
readme-doctor --json --min-score 80
for repo in ~/work/projects/*/; do readme-doctor "$repo" --min-score 60 || echo "需要补：$repo"; done
```

## 在 CI 里复用

不想每个仓库都写一遍安装步骤的话，直接调这个仓库的可复用工作流：

```yaml
jobs:
  readme:
    uses: AAAAyano206/readme-doctor/.github/workflows/readme-check.yml@v0.1.1
    with:
      min-score: 75
```

## 检查项

| 项目 | 说明 |
| --- | --- |
| 找得到 README | `README.md` / `.markdown` / `.rst` / `.txt` |
| 一级标题 | 有 `# 标题` |
| 简介 | 标题后第一段非空文字（≤280 字） |
| 安装 / 快速开始 | 有对应小节 |
| 用法 / 示例 | 有对应小节 |
| 代码块 | 至少一个 ``` |
| 徽章 | shields.io / badgen 之类的图片 |
| 截图 | 非徽章的图片引用 |
| 许可证 | 写了 License 小节，或有 LICENSE 文件 |
| 开发 / 贡献 | 有对应小节 |
| 本地链接 | 相对路径链接指向的文件存在 |
| TODO 占位 | 出现 TODO/FIXME 会提醒 |

## 数据与隐私

纯本地静态检查，不联网、不上传、不修改文件。

## 开发

```bash
uv venv .venv && uv pip install -e ".[dev]"
.venv/bin/python -m pytest
```

## 发版

```bash
git tag -a v0.2.0 -m "v0.2.0" && git push origin main v0.2.0
```

## License

MIT © 2026 ayano
