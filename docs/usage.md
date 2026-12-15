# 使用说明

## 安装

```bash
pip install -e ".[dev]"      # 开发
# 或
pip install coursekit        # 发布到 PyPI 后
```

核心渲染零依赖；提取/OCR 需：

```bash
pip install -r requirements-extract.txt
```

## 1. 下载公式引擎

```bash
coursekit fetch
# 默认写入仓库根 assets/ 或 ~/.cache/coursekit/
# 也可指定：coursekit fetch --dest ./assets/mathjax-tex-svg.js
```

引擎约 2 MB，下载后校验 SHA256。也可用环境变量指定：

```bash
export COURSEKIT_MATHJAX=/path/to/mathjax-tex-svg.js
```

## 2. 生成骨架

```bash
coursekit scaffold output/report.md \
  --title "示例汇报" \
  --course "示例课程" \
  --date "2026-11-27" \
  --sections "定义,计算,应用"

coursekit scaffold output/detailed.md --detailed --title "示例（精讲）" --sections "概念,方法"
```

## 3. 渲染

```bash
# 不指定模式会询问；非交互环境默认 inline
coursekit render output/report.md output/report.html --notes

# 显式指定
coursekit render output/report.md output/report.html --notes --mathjax-mode link
```

| 参数 | 说明 |
|---|---|
| `--notes` | 启用笔记抽屉 |
| `--mathjax-mode` | `inline` / `link` / `cdn` / `none` |
| `--title` | `<title>` 文本 |
| `--mathjax` | 指定引擎路径 |
| `--no-fetch` | 引擎缺失时不自动下载 |

## 3.5 作业详解（hw）

```bash
coursekit hw scaffold output/hw.md --title "HW 详解" --problems "P1 不动点,P2 牛顿"
coursekit hw render output/hw.md output/hw.html --mathjax-mode inline --notes
```

每题按「题目 / 核心知识点 / 解题思路 / 详细解答 / 图解 / 易错提醒」五段式组织，插图用 `svg` 代码块内嵌。详见 [hw.md](hw.md)。

## 4. 从课件提取（可选）

```bash
coursekit extract lecture.pdf --out work --images --ocr
# 输出 work/text_draft.md + work/pages/*.png
```

`--ocr` 对无文本层的页面做识别，较慢；也可只 `--images` 后人工整理。

## 5. 打包

```bash
coursekit pack output output/report.zip
```

## 6. 本地预览

```bash
python -m http.server 8000 -d output
# 打开 http://localhost:8000/report.html
```

`link` 模式下请确保 HTML 与 `mathjax-tex-svg.js` 同目录。