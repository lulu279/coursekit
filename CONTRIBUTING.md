# 贡献指南

感谢参与。请先阅读 `AGENTS.md` 与 `HANDOFF.md`。

## 开发环境

```bash
git clone https://github.com/lulu279/coursekit.git
cd coursekit
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
coursekit fetch
```

## 提交前

```bash
ruff check .
pytest -q
python scripts/build_examples.py --site _site
```

## 提交规范

使用 Conventional Commits：

- `feat: 支持自定义主题`
- `fix: 修复表格内公式被切分`
- `docs: 补充 FAQ`
- `refactor: 拆分 extract 模块`
- `test: 增加 modes 测试`
- `chore: 升级 ruff`

## PR 要求

- 描述改动动机与影响范围；
- 附最小复现/示例；
- 勾选"未提交课程材料"；
- 一次 PR 只做一件事。

## 红线

- **禁止**提交课程 PDF/PPTX、课程汇报、OCR 全文、截图；
- 示例必须自创或使用可再分发数据；
- 不要在 Issue/PR 中粘贴课件原文。