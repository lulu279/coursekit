# 作业详解（hw）写作规范

> 面向作业 / 习题报告的「逐题精讲」功能：`coursekit hw`。它与 `coursekit render` 共用同一套 Markdown 子集、MathJax 四种引擎模式与笔记抽屉，只是额外提供作业模板与版式。

## 1. 命令

```bash
# 生成骨架（--problems 用逗号分隔题目名；也可用 --count 生成 N 道空题）
coursekit hw scaffold output/hw.md --title "HW 详解" --problems "P1 不动点,P2 牛顿法"

# 渲染（模式同 render：inline / link / cdn / none）
coursekit hw render output/hw.md output/hw.html --mathjax-mode inline --notes
```

- `inline`：单文件离线（约 2 MB），适合作业外发。
- `link`：约 100 KB，需与 `mathjax-tex-svg.js` 同目录。
- `cdn`：需联网。
- `none`：正文无公式时。

## 2. 每题的五段式

每个题目是一个二级标题 `## Pn 标题`，下含五个三级标题，顺序固定：

| 段落 | 内容要求 |
|---|---|
| `### 题目` | 忠实抄录/改写题目，含小问、精度要求、初始条件；**不得篡改数据** |
| `### 核心知识点` | 公式、适用条件、对应讲次；公式写清符号 |
| `### 解题思路` | 3–5 步 |
| `### 详细解答` | 逐步推导，关键中间值用表格；答案用引用块 `> **答案**：…` |
| `### 图解` | `svg` 代码块内嵌矢量图（可选） |
| `### 易错提醒` | 3–4 条，附原因 |

## 3. 内嵌图：`svg` 代码块

`render.py` 会把 **info 为 `svg`** 的代码块原样输出为 `<figure class="figure">…</figure>`，不做 HTML 转义：

````text
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 200" width="100%">
  <rect width="480" height="200" fill="#fff"/>
  <text x="240" y="104" text-anchor="middle">示意图</text>
</svg>
```
````

要点：
- SVG 内文本中的 `<`、`&` 必须写成 `&lt;`、`&amp;`（XML 合法性）。
- 其它语言的代码块仍是普通代码块（会转义）。
- 无图时可删除整个 `svg` 代码块。

## 4. 质量要求（供 Agent 自检）

1. 所有数值必须经程序或手算核对；不写「显然/易得」跳步。
2. 每个答案给出**精确值 + 近似值**两种形式。
3. 误差/阶的讨论给出比值或量级依据。
4. 记号若有歧义（如复合 Simpson 的 $S_n$），在题内说明采用的口径。
5. 不得写入真实课程原文、截图、OCR 全文；示例用自创内容。

## 5. 与 `render` 的关系

`hw render` = `render.convert` + 作业版式样式（`#content h2/h3` 卡片化、`figure.figure` 居中）。因此：

- 所有 `render` 的能力（目录、表格、笔记抽屉、四种 MathJax 模式）都可用；
- 新增的仅是一个专用模板 `templates/report_hw.md` 与 `svg` 代码块支持。
