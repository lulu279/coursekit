# HANDOFF — 给下一个 Agent 的交接说明

本文件说明**本次一共上传了什么、没有上传什么、如何继续**。修改仓库前请先读本文件与 `AGENTS.md`。

---

## 1. 仓库定位

`coursekit` 是一个**课件结构化工具**：把 PDF/PPTX 整理成可离线阅读的 HTML 汇报（MathJax 公式 + 目录 + 笔记抽屉）。

**仓库只包含工具、模板、文档、自创示例。不包含任何课程课件、课程汇报、OCR 全文或截图。**

---

## 2. 本次上传清单（仓库内应存在的文件）

```
.github/
  workflows/ci.yml
  workflows/pages.yml
  ISSUE_TEMPLATE/bug_report.md
  ISSUE_TEMPLATE/feature_request.md
  PULL_REQUEST_TEMPLATE.md
.gitattributes
.editorconfig
.gitignore
AGENTS.md
CHANGELOG.md
CODE_OF_CONDUCT.md
CONTRIBUTING.md
HANDOFF.md
LICENSE
Makefile
README.md
SECURITY.md
pyproject.toml
requirements.txt
requirements-dev.txt
requirements-extract.txt
src/coursekit/
  __init__.py
  __main__.py
  assets.py
  cli.py
  hw.py
  render.py
  templates/report.md
  templates/report_detailed.md
  templates/report_hw.md
examples/demo.md
examples/hw_demo.md
examples/demo_data/README.md
scripts/fetch_mathjax.py
scripts/build_examples.py
tests/test_render.py
tests/test_modes.py
tests/test_cli.py
tests/test_hw.py
docs/usage.md
docs/modes.md
docs/detailed-guide.md
docs/hw.md
docs/faq.md
```

---

## 3. 明确**没有**上传的内容（也不应上传）

| 内容 | 原因 |
|---|---|
| `assets/mathjax-tex-svg.js`（约 2 MB） | 体积大；改为 `coursekit fetch` 下载并校验 SHA256（`.gitignore` 已排除） |
| 任何 `output/` 产物 | 生成物，不入库；Pages 在 CI 构建 |
| 课程 PDF / PPTX | 版权归作者/学校，禁止公开 |
| 课程汇报 `*汇报*`、OCR 全文、页面截图 | 同上 |
| `work*/`、`_site/`、`__pycache__/`、`.venv/` | 临时/生成/依赖 |

`.gitignore` 已包含 `*.pdf`、`*.pptx`、`数值分析*/`、`*汇报*`、`work*/` 作为双保险。

---

## 4. 环境与命令

```bash
pip install -e ".[dev]"
coursekit fetch                                  # 下载 MathJax（写入 assets/，已 gitignore）
ruff check .
pytest -q
python scripts/build_examples.py --site _site    # 构建 Pages 演示（link 模式）
python -m http.server 8000 -d _site              # 本地预览
```

CLI 子命令：`fetch / scaffold / render / extract / pack`；作业详解：`hw scaffold` / `hw render`。
`render` 未指定 `--mathjax-mode` 时会询问（非交互环境默认 `inline`）。

---

## 5. 关键实现点

- `src/coursekit/render.py`：Markdown → HTML 核心。
  - 支持标题/列表/表格/引用/代码块、行内 `$...$`、块级 `$$...$$`；
  - 数学片段先保护（占位符）再解析，避免表格 `|` 与 `*` 冲突；
  - 四种引擎模式由 `mathjax_mode` 控制；
  - `notes=True` 注入笔记抽屉（索引/搜索/导入导出，localStorage）。
- `src/coursekit/assets.py`：MathJax 3.2.2 的下载与 SHA256 校验。
- `src/coursekit/hw.py`：作业详解（五段式模板 + 版式）；`render.py` 新增 `svg` 代码块（原样输出 `<figure>`）。
- `src/coursekit/cli.py`：参数解析、模板定位、`link` 模式自动复制引擎。
- 模板占位符：`{{TITLE}}`、`{{COURSE}}`、`{{DATE}}`、`{{CHAPTERS}}`。

---

## 6. 已知限制

1. **引擎不入库**：首次必须 `coursekit fetch`；CI 已包含该步骤。
2. **`link` 模式**：HTML 必须与 `mathjax-tex-svg.js` 同目录；否则公式显示为 `$...$`。
3. **`file://` 权限**：Windows 下可能出现 `ERR_ACCESS_DENIED`（MOTW/权限/杀软）。排查见 `docs/faq.md`；兜底用 `inline` 单文件。
4. **OCR 可选**：`rapidocr-onnxruntime` 需额外安装；无文本层的 PDF 建议人工整理。
5. **笔记**：仅存浏览器 `localStorage`，无后端；重要内容请用「导出 JSON」备份。
6. **浏览器验证**：某些沙箱环境缺 `libatomic.so.1` 会导致 Playwright 无法启动，此时用静态校验（结构/定界符/锚点）。

---

## 7. 发布到 GitHub 的步骤

```bash
cd coursekit-repo
git init
git add .
git commit -m "feat: initial coursekit v0.1.0"

# 方式 A：GitHub CLI
gh repo create coursekit --public --source=. --remote=origin --push

# 方式 B：网页新建仓库后
git remote add origin https://github.com/<you>/coursekit.git
git push -u origin main
```

发布后：

1. **Settings → Pages**：Source 选 `GitHub Actions`（`pages.yml` 已就绪）。
2. 等 `ci` 与 `pages` 两个 workflow 变绿；访问 Pages 链接确认公式正常。
3. **Releases → Draft a new release**：tag `v0.1.0`，附一个 `inline` 模式示例 HTML（可选）。
4. 开启 **Dependabot**（Settings → Code security）。
5. 可选：`pip install build && python -m build` 后发布到 PyPI。

---

## 8. 变更规范

- 提交信息用 Conventional Commits：`feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`。
- 版本语义化：`0.1.0` → `0.1.1`（修复）→ `0.2.0`（功能）。
- 改模板/渲染后必须：`ruff check .` + `pytest -q` + 构建示例。
- 任何 PR 都必须确认**未提交课程材料**（见 PR 模板勾选项）。

---

## 9. 待办（Roadmap）

- [ ] `docs/` 补英文版与截图/GIF
- [ ] `examples/demo_data/` 放一份自创 5 页假课件，跑通 `extract → render`
- [ ] 增加 `--theme`（配色）与打印样式开关
- [ ] 笔记支持"按课程合并导出"
- [ ] 可选 Docker 镜像
- [ ] PyPI 发布

---

## 10. 合规红线（务必遵守）

1. **不得**把课程 PDF/PPTX、逐页转录、课程汇报、截图提交到公开仓库。
2. 示例必须是**自创内容**（可用公开数据集或虚构数据）。
3. 不要在 Issue/PR 中粘贴课件原文。
4. 对外描述用"格式整理工具"，不要用"代写/包过"等表述。