# coursekit

把 PDF/PPTX 课件整理成**结构化、可离线阅读的 HTML 汇报**：LaTeX 公式由 MathJax 渲染，自带目录与笔记抽屉（索引 / 全文搜索 / 导入导出）。

- 确定性部分自动化：文本提取、图片渲染、OCR 兜底、公式渲染、目录、笔记、打包。
- 结构化模板：全局地图 → 分模块详解 → 公式速查 → 中英术语 → 自测 → 易错点。
- 体积可选：公式引擎支持**内嵌 / 外链 / CDN / 不加载**四种模式。
- 精讲可选：完整版与精讲版（解读 / 推导 / 算例 / 联系）两套模板。
- 作业详解：`coursekit hw` 提供逐题五段式模板与 `svg` 内嵌图，适合作业/习题精讲。

> 本项目只处理**格式与结构**，不包含任何课程原文；使用者需自行确保对素材有使用权。

---

## 快速开始

```bash
git clone https://github.com/lulu279/coursekit.git
cd coursekit
pip install -e ".[dev]"

# 1) 下载公式引擎（约 2 MB，不纳入仓库）
coursekit fetch

# 2) 生成骨架
coursekit scaffold output/report.md --title "示例汇报" --sections "定义,计算,应用"

# 3) 渲染（不指定模式时会询问）
coursekit render output/report.md output/report.html --notes

# 4) 预览
python -m http.server 8000 -d output
```

从课件提取（可选依赖）：

```bash
pip install -r requirements-extract.txt
coursekit extract lecture.pdf --out work --images --ocr
```

---

## 公式引擎的四种模式

| 模式 | 单份体积 | 离线 | 适用 |
|---|---|---|---|
| `inline`（内嵌） | 约 2 MB | 是（单文件） | 单独发给别人 |
| `link`（外链同目录） | 约 80–120 KB | 是（需带 js） | 打包/网盘/站点 |
| `cdn` | 约 90 KB | 否（需联网） | 自己看、临时分享 |
| `none` | 约 70–90 KB | 是 | 正文无公式 |

```bash
coursekit render report.md report.html --notes --mathjax-mode link
```

详见 [docs/modes.md](docs/modes.md)。

---

## 精讲版

对每个知识条目补四类内容：**解读**（直觉与符号）、**推导**（不跳步）、**算例**（可核对）、**联系**（前后知识）。

```bash
coursekit scaffold output/detailed.md --detailed --title "示例" --sections "概念,方法"
```

规范见 [docs/detailed-guide.md](docs/detailed-guide.md)。

---

## 作业详解（hw）

面向作业 / 习题的「逐题精讲」：每题按 **题目 → 核心知识点 → 解题思路 → 详细解答 → 图解 → 易错提醒** 组织，答案放入引用块，插图用 `svg` 代码块内嵌（无需外部图片）。

```bash
coursekit hw scaffold output/hw.md --title "HW 详解" --problems "P1 不动点,P2 牛顿"
coursekit hw render output/hw.md output/hw.html --mathjax-mode inline --notes
```

- 复用 `render` 的四种公式引擎模式与笔记抽屉；单文件离线用 `inline`。
- `svg` 代码块会被原样渲染为 `<figure>`；其它代码块仍按代码转义。
- 规范见 [docs/hw.md](docs/hw.md)。

---

## 目录结构

```
src/coursekit/      CLI 与渲染核心（templates/、hw.py 随包分发）
examples/           自创示例（demo.md、hw_demo.md、demo_data/）
scripts/            fetch_mathjax.py、build_examples.py
tests/              pytest
docs/               用法、模式、精讲规范、FAQ
.github/            CI 与 Pages
```

---

## 开发

```bash
pip install -e ".[dev]"
ruff check .
pytest -q
python scripts/build_examples.py --site _site   # 本地预览构建
```

CI 会跑 lint、测试、构建示例，并拒绝大于 5 MB 的非 `assets/` 文件。

---

## 合规与边界

- 不提供「代写 / 包过」，只做格式与结构。
- 原始课件版权归作者/学校；**不要**把课件原文、截图、逐页转录作为商品或公开内容。
- 代码 MIT；示例内容可自行替换；第三方组件（MathJax）遵循其许可证（Apache-2.0）。

---

## 许可证

MIT，见 [LICENSE](LICENSE)。