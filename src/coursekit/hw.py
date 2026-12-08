# -*- coding: utf-8 -*-
"""作业详解（hw）：把「逐题五段式」的作业 Markdown 渲染成 HTML 报告。

设计目标：
- 与 ``coursekit render`` 共用同一套 Markdown 子集、MathJax 四种模式与笔记抽屉；
- 额外提供作业报告专用模板 ``templates/report_hw.md`` 与少量版式样式；
- 支持在 Markdown 中用 `svg` 代码块内嵌矢量插图（由 render.py 原样输出为 <figure>）。

典型用法::

    coursekit hw scaffold out/hw.md --title "HW 详解" --problems "P1 不动点,P2 牛顿"
    coursekit hw render out/hw.md out/hw.html --mathjax-mode inline --notes
"""
from pathlib import Path

from . import render as core_render

TEMPLATES = Path(__file__).resolve().parent / "templates"
HW_TEMPLATE = TEMPLATES / "report_hw.md"

_MARK = "作业详解（hw）增强样式"
HW_CSS = (
    "\n/* ===== " + _MARK + " ===== */\n"
    "#content h2 { background:#f4f7ff; border-left:6px solid #3b6ef6; "
    "padding:10px 16px; border-radius:8px; }\n"
    "#content h3 { border-left:4px solid #c9d6f2; padding-left:10px; }\n"
    "figure.figure { margin:1.2em 0; text-align:center; }\n"
    "figure.figure svg { max-width:100%; height:auto; }\n"
)


def problem_block(name: str) -> str:
    """返回单个题目的五段式 Markdown 骨架。"""
    return f"""## {name}

### 题目

（在此抄录或改写题目，含小问、精度要求与初始条件；保留原始数据，勿改写数值。）

### 核心知识点

（列出公式、适用条件与对应讲次。行内用 `$...$`，块级用 `$$...$$`。）

### 解题思路

1. （第一步：识别题型与方法）
2. （第二步：列出公式与已知量）
3. （第三步：计算与验算）

### 详细解答

（逐步推导，关键中间值建议用表格：）

| 步骤 | 量 | 值 |
|---|---|---|
| 1 | — | — |

> **答案**：（精确值 / 近似值 / 结论）

### 图解

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 200" width="100%">
  <!-- 用 SVG 画函数曲线 / 迭代轨迹 / 误差图；无图时删除整个 svg 代码块 -->
  <rect x="0" y="0" width="480" height="200" fill="#ffffff"/>
  <text x="240" y="104" text-anchor="middle" fill="#94a3b8" font-size="14">在此放置示意图（SVG）</text>
</svg>
```

### 易错提醒

- （易错点 1，附原因）
- （易错点 2，附原因）
"""


def build_markdown(title, course="", date="", problems=None, count=1):
    """根据模板生成作业详解 Markdown。problems 为题目名列表，缺省用 Problem 1..count。"""
    tpl = HW_TEMPLATE.read_text(encoding="utf-8")
    names = [str(p).strip() for p in (problems or []) if str(p).strip()]
    if not names:
        names = ["Problem %d" % i for i in range(1, max(1, count) + 1)]
    blocks = "\n\n---\n\n".join(problem_block(n) for n in names)
    return (
        tpl.replace("{{TITLE}}", title)
        .replace("{{COURSE}}", course or "")
        .replace("{{DATE}}", date or "")
        .replace("{{PROBLEMS}}", blocks)
    )


def render(md_text, title, mathjax_path=None, notes=False, mathjax_mode="inline"):
    """渲染作业详解：复用 core_render.convert，并追加作业版式样式。"""
    html = core_render.convert(md_text, title, mathjax_path, notes=notes, mathjax_mode=mathjax_mode)
    if _MARK not in html:
        html = html.replace("</style>", HW_CSS + "</style>", 1)
    return html
