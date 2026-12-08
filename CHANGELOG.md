# Changelog

本项目遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [未发布]

### 新增
- CLI：新增 `hw` 子命令（`hw scaffold` / `hw render`），面向作业/习题的逐题五段式报告
- 模板：新增 `templates/report_hw.md`
- 渲染：支持 `svg` 代码块内嵌矢量图（原样输出为 `<figure class="figure">`）
- 文档：新增 `docs/hw.md`；README/AGENTS 补充作业详解用法；新增 `examples/hw_demo.md`

### 修复
- CI：移除矩阵中的 Python 3.9——该版本已 EOL 且 runner 镜像不再提供，`setup-python` 会直接失败（代码仍兼容 3.9）

## [0.1.0] - 2026-11-27

### 新增
- CLI：`fetch` / `scaffold` / `render` / `extract` / `pack`
- Markdown → 单文件 HTML：目录、表格、代码块、引用
- LaTeX 公式渲染（MathJax 3.2.2，SVG，无需字体）
- 四种引擎模式：`inline` / `link` / `cdn` / `none`
- 笔记抽屉：章节索引、全文搜索（高亮）、导入导出（MD/JSON）、清空
- 完整版与精讲版两套模板
- PDF/PPTX 文本提取（可选 OCR）
- CI（lint/test/build/大文件检查）与 GitHub Pages 演示

### 已知限制
- 引擎不入库，首次需 `coursekit fetch`
- `link` 模式需 HTML 与 `mathjax-tex-svg.js` 同目录
- 笔记仅存浏览器 `localStorage`