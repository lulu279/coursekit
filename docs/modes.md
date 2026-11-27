# 公式引擎的四种模式

HTML 的体积几乎全部来自公式引擎（MathJax 约 2.1 MB），正文本身只有几十 KB。`coursekit` 提供四种模式：

| 模式 | 命令 | 单份体积 | 离线 | 适用场景 | 注意 |
|---|---|---|---|---|---|
| `inline` | `--mathjax-mode inline` | 约 2.1 MB | 是 | 单文件发给别人、U 盘/邮件 | 每份都带引擎，多份浪费 |
| `link` | `--mathjax-mode link` | 约 80–120 KB | 是 | 打包分发、网盘、课程站点 | **必须与 `mathjax-tex-svg.js` 同目录** |
| `cdn` | `--mathjax-mode cdn` | 约 90 KB | 否 | 自己看、临时分享、网页托管 | 断网/内网不渲染 |
| `none` | `--mathjax-mode none` | 约 70–90 KB | 是 | 正文无公式，或公式已预渲染 | 有 `$...$` 时不会渲染 |

## 实测

以一份约 400 个公式的汇报为例：

| 形态 | 大小 | gzip |
|---|---|---|
| inline | 2.10 MB | 0.67 MB |
| link | 95 KB | 24 KB |
| 引擎（共享一份） | 2.06 MB | 660 KB |

## 选择建议

- **批量交付/网盘**：`link`（所有 HTML 共用一个 js，总大小可降一个数量级）。
- **单文件外发**：`inline`（最稳，不怕对方缺文件）。
- **自己看/托管**：`cdn`。
- **无公式**：`none`。

## 常见问题

**公式显示为 `$...$` 源码**
：`link` 模式缺 js，或 js 不在 HTML 同目录。把 `mathjax-tex-svg.js` 复制到 HTML 旁边。

**浏览器报 `ERR_ACCESS_DENIED`**
：文件在，但被拒绝读取（Windows 的"来自网络"标记、权限、杀软、OneDrive 占位）。见 `faq.md`。

**`link` 模式打包后对方打不开公式**
：打包时漏了 js。分发前检查 zip 内是否包含 `mathjax-tex-svg.js`。

**引擎是否必须提交到仓库？**
：不必。用 `coursekit fetch` 下载并校验；CI 已包含该步骤。