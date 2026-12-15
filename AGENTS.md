# AGENTS.md — 仓库工作约定

本文件供自动化 Agent 与贡献者阅读。开始修改前，先读 `HANDOFF.md`（本次上传清单与交接）。

## 项目速览

- 目标：把课件整理成结构化 HTML 汇报（MathJax 公式 + 目录 + 笔记）。
- 入口：`src/coursekit/cli.py`；渲染核心：`src/coursekit/render.py`。
- 模板：`src/coursekit/templates/report.md`、`report_detailed.md`、`report_hw.md`。
- 作业详解：`src/coursekit/hw.py`（入口 `coursekit hw scaffold/render`），规范见 `docs/hw.md`。
- 引擎：不入库，用 `coursekit fetch` 下载（`src/coursekit/assets.py`）。
- 渲染特性：`svg` 代码块原样输出为 `<figure>`（内嵌矢量图），勿改为转义。

## 常用命令

```bash
pip install -e ".[dev]"
coursekit fetch
coursekit hw scaffold output/hw.md --title "HW" --problems "P1 主题"
coursekit hw render output/hw.md output/hw.html --mathjax-mode link
ruff check .
pytest -q
python scripts/build_examples.py --site _site
```

## 代码约定

- Python 3.9+；行宽 120（ruff 配置在 `pyproject.toml`）。
- 修改 `render.py` 时注意：
  - 数学片段必须先保护再解析（避免表格 `|`、`*` 与之冲突）；
  - 新增 HTML 元素要同时考虑打印样式与移动端；
  - 不要引入新的运行时依赖（核心渲染零依赖）。
- 模板占位符：`{{TITLE}}` / `{{COURSE}}` / `{{DATE}}` / `{{CHAPTERS}}`。

## 禁止事项

- **不要**提交课程 PDF/PPTX、课程汇报、OCR 全文、截图。
- **不要**提交 `assets/`、`output/`、`_site/`、`__pycache__/`。
- 不要在示例中使用真实课程材料；用自创/虚构数据。

## 提交前自检

1. `ruff check .` 通过
2. `pytest -q` 通过
3. `git status` 中无课程材料与大文件
4. 若改了模板，构建一次示例确认无渲染错误

## 交接

- `HANDOFF.md`：上传/未上传清单、发布步骤、已知限制、Roadmap。
- `docs/faq.md`：常见渲染问题（404、`ERR_ACCESS_DENIED`、公式不显示）。