# 常见问题（FAQ）

## 公式显示为 `$...$` 源码

- `link` 模式：`mathjax-tex-svg.js` 不在 HTML 同目录。把它复制到 HTML 旁边。
- `cdn` 模式：没联网，或 CDN 被拦截。改用 `inline`。
- `none` 模式：本就不加载引擎。

## Network 面板显示 404

文件**不存在**。检查路径层级与文件名（大小写、`(1)`、`.js.txt`）。

## Network 面板显示 `ERR_ACCESS_DENIED`

文件存在但被**拒绝读取**。常见原因：

1. Windows"来自网络"标记：右键 js → 属性 → 勾选"解除锁定"；
2. 权限不足：属性 → 安全 → 给当前用户读取权限；或复制到桌面新建目录；
3. OneDrive 云占位：右键"始终保留在此设备上"；
4. 杀毒/安全软件拦截：临时退出测试；
5. 微信/QQ 内置浏览器：换 Chrome / Edge / Firefox。

兜底：用 `inline` 单文件版，或用本地 HTTP：

```bash
python -m http.server 8000
# 打开 http://localhost:8000/xxx.html
```

## 中文文件名/路径乱码

终端与文件系统用 UTF-8；Windows 可 `chcp 65001`。尽量用英文文件名。

## OCR 很慢或装不上

OCR 是可选依赖。可先 `extract --images` 导出图片人工整理，再 `render`。

## 笔记会丢吗

笔记存在浏览器 `localStorage`。换浏览器、清站点数据会丢失；重要内容用「导出 JSON」备份。

## 打包后对方打不开公式

`link` 模式漏了 `mathjax-tex-svg.js`。检查 zip 内容，确保 js 与 HTML 同目录；或改发 `inline` 单文件。

## 为什么仓库里没有 MathJax

引擎约 2 MB，不纳入版本库。首次运行 `coursekit fetch` 下载并校验；CI 会自动执行。

## 浏览器自动验证失败（libatomic）

某些沙箱环境缺 `libatomic.so.1`，Playwright 无法启动。这与生成的 HTML 无关，可用静态校验或换环境。