# -*- coding: utf-8 -*-
"""coursekit 命令行入口。

子命令：
  scaffold  生成报告骨架（--detailed 使用精讲版模板）
  render    Markdown -> 单文件 HTML（--notes 启用笔记；--mathjax-mode 选择引擎模式）
  extract   PDF/PPTX -> 文本草稿 + 页面图片（可选 OCR）
  fetch     下载并校验 MathJax 引擎
  pack      打包目录为 zip
  hw        作业详解：scaffold / render（逐题五段式，支持 svg 内嵌图）
"""
import argparse
import os
import shutil
import sys
import zipfile
from pathlib import Path

from . import assets as mjassets
from . import hw as hw_report
from . import render as core_render

TEMPLATES = Path(__file__).resolve().parent / "templates"
REPORT_TEMPLATE = TEMPLATES / "report.md"
DETAILED_TEMPLATE = TEMPLATES / "report_detailed.md"


def _read(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def _write(path: Path, text: str) -> None:
    p = Path(path)
    if p.parent:
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _ask_mode() -> str:
    """未指定 --mathjax-mode 时询问；非交互环境默认 inline。"""
    if not sys.stdin.isatty():
        print("[提示] 未指定 --mathjax-mode；非交互环境默认 inline（单文件离线，约 2 MB）。")
        print("       如需减小体积，请显式传 --mathjax-mode link（约 100 KB，需同目录 js）。")
        return "inline"
    print("\n请选择公式引擎打包方式：")
    print("  1) inline  内嵌引擎：单文件离线可用，约 2 MB（默认）")
    print("  2) link    外链同目录：单文件约 80–120 KB，需与 mathjax-tex-svg.js 一起分发")
    print("  3) cdn     引用 CDN：最小（约 90 KB），但阅读时需联网")
    print("  4) none    不加载引擎（正文无公式时）")
    choice = input("输入 1/2/3/4（回车默认 1）：").strip() or "1"
    mode = {"1": "inline", "2": "link", "3": "cdn", "4": "none"}.get(choice, "inline")
    print("已选择：%s\n" % mode)
    return mode


def cmd_fetch(a):
    path = mjassets.ensure(a.dest, force=a.force)
    print("[fetch] 已就绪：%s" % path)


def cmd_scaffold(a):
    tpl_path = Path(a.template) if a.template else (DETAILED_TEMPLATE if a.detailed else REPORT_TEMPLATE)
    tpl = _read(tpl_path)
    sections = [s.strip() for s in (a.sections or "").split(",") if s.strip()]
    if sections:
        blocks = []
        for i, name in enumerate(sections, 1):
            blocks.append(
                "## %d\u3000%s\n\n"
                "### %d.1 概念与直觉\n\n（TODO：一句话说清它解决什么问题、与前置知识的联系）\n\n"
                "### %d.2 关键公式\n\n$$\n\\text{（TODO：公式，写清符号定义与适用条件）}\n$$\n\n"
                "### %d.3 例题\n\n（TODO：给一个可核对的小例子，写出完整步骤）\n\n"
                "### %d.4 易错点\n\n- （TODO）\n"
                % (i, name, i, i, i, i)
            )
        chapters = "\n---\n\n".join(blocks)
    else:
        chapters = "## 1\u3000（章节名）\n\n（TODO：按模板补全）\n"
    out = (tpl.replace("{{TITLE}}", a.title)
              .replace("{{COURSE}}", a.course or "")
              .replace("{{DATE}}", a.date or "")
              .replace("{{CHAPTERS}}", chapters))
    _write(a.output, out)
    print("[scaffold] %s" % a.output)


def cmd_render(a):
    md = _read(a.input)
    title = a.title or os.path.splitext(os.path.basename(a.output))[0]
    mode = a.mathjax_mode or _ask_mode()

    mj = Path(a.mathjax) if a.mathjax else mjassets.default_path()
    if mode in ("inline", "link") and not mj.exists():
        if a.no_fetch:
            raise SystemExit("找不到公式引擎：%s（可运行 `coursekit fetch`，或加 --mathjax 指定路径）" % mj)
        mj = mjassets.ensure()

    html = core_render.convert(md, title, str(mj) if mj.exists() else None,
                               notes=a.notes, mathjax_mode=mode)
    _write(a.output, html)

    if mode == "link":
        dst = Path(a.output).resolve().parent / mj.name
        if Path(mj).resolve() != dst.resolve():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(mj, dst)

    print("[render] %s (%d bytes, notes=%s, mathjax=%s)"
          % (a.output, len(html.encode("utf-8")), a.notes, mode))


def cmd_hw_scaffold(a):
    problems = [s.strip() for s in (a.problems or "").split(",") if s.strip()]
    md = hw_report.build_markdown(
        a.title, course=a.course or "", date=a.date or "", problems=problems, count=a.count
    )
    _write(a.output, md)
    print("[hw scaffold] %s" % a.output)


def cmd_hw_render(a):
    md = _read(a.input)
    title = a.title or os.path.splitext(os.path.basename(a.output))[0]
    mode = a.mathjax_mode or _ask_mode()

    mj = Path(a.mathjax) if a.mathjax else mjassets.default_path()
    if mode in ("inline", "link") and not mj.exists():
        if a.no_fetch:
            raise SystemExit("找不到公式引擎：%s（可运行 `coursekit fetch`，或加 --mathjax 指定路径）" % mj)
        mj = mjassets.ensure()

    html = hw_report.render(
        md, title, str(mj) if mj.exists() else None, notes=a.notes, mathjax_mode=mode
    )
    _write(a.output, html)

    if mode == "link":
        dst = Path(a.output).resolve().parent / mj.name
        if Path(mj).resolve() != dst.resolve():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(mj, dst)

    print("[hw render] %s (%d bytes, notes=%s, mathjax=%s)"
          % (a.output, len(html.encode("utf-8")), a.notes, mode))


def cmd_extract(a):
    ext = Path(a.input).suffix.lower()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pages = out / "pages"
    pages.mkdir(exist_ok=True)
    if ext == ".pdf":
        text = _extract_pdf(a, pages)
    elif ext == ".pptx":
        text = _extract_pptx(a)
    else:
        raise SystemExit("仅支持 .pdf / .pptx")
    draft = out / "text_draft.md"
    _write(draft, text)
    print("[extract] 草稿: %s" % draft)
    print("[next] 在草稿上补全公式与讲解，再执行 render。")


def _extract_pdf(a, pages: Path) -> str:
    try:
        import pymupdf
    except ImportError:
        raise SystemExit("缺少 pymupdf：pip install pymupdf") from None
    doc = pymupdf.open(a.input)
    parts = ["# %s 文本草稿\n" % Path(a.input).stem]
    ocr = None
    if a.ocr:
        try:
            from rapidocr_onnxruntime import RapidOCR
            ocr = RapidOCR()
        except Exception as e:
            print("[warn] OCR 不可用：%s" % e)
    for i in range(doc.page_count):
        page = doc[i]
        text = page.get_text().strip()
        img = pages / ("p%02d.png" % (i + 1))
        if a.images or a.ocr:
            page.get_pixmap(dpi=a.dpi).save(str(img))
        if ocr and not text:
            try:
                res, _ = ocr(str(img))
                text = "\n".join(row[1] for row in (res or []))
            except Exception:
                pass
        parts.append("## 第 %d 页\n\n%s\n" % (i + 1, text if text else "（无文本层，建议对照图片手工整理）"))
    return "\n".join(parts)


def _extract_pptx(a) -> str:
    try:
        from pptx import Presentation
    except ImportError:
        raise SystemExit("缺少 python-pptx：pip install python-pptx") from None
    prs = Presentation(a.input)
    parts = ["# %s 文本草稿\n" % Path(a.input).stem]
    for i, slide in enumerate(prs.slides, 1):
        buf = []
        for sh in slide.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip():
                buf.append(sh.text_frame.text.strip())
            if getattr(sh, "has_table", False):
                for r in sh.table.rows:
                    buf.append(" | ".join(c.text.strip() for c in r.cells))
        body = "\n\n".join(buf) if buf else "（本页为图片/图表，需 OCR 或人工整理）"
        parts.append("## 第 %d 页\n\n%s\n" % (i, body))
    return "\n".join(parts)


def cmd_pack(a):
    base = Path(a.dir).resolve()
    if not base.is_dir():
        raise SystemExit("目录不存在: %s" % base)
    out = Path(a.output).resolve()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".venv", "node_modules", "_site")]
            for f in files:
                p = Path(root) / f
                if p.resolve() == out:
                    continue
                z.write(p, p.relative_to(base))
    print("[pack] %s (%d bytes)" % (out, out.stat().st_size))


def build_parser():
    p = argparse.ArgumentParser(prog="coursekit", description="课件/讲义结构化汇报工具包")
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fetch", help="下载并校验 MathJax 引擎")
    f.add_argument("--dest", default=None)
    f.add_argument("--force", action="store_true")
    f.set_defaults(func=cmd_fetch)

    s = sub.add_parser("scaffold", help="生成报告骨架")
    s.add_argument("output")
    s.add_argument("--title", default="课程汇报")
    s.add_argument("--course", default="")
    s.add_argument("--date", default="")
    s.add_argument("--sections", default="")
    s.add_argument("--template", default=None)
    s.add_argument("--detailed", action="store_true", help="使用精讲版模板")
    s.set_defaults(func=cmd_scaffold)

    r = sub.add_parser("render", help="Markdown -> 单文件 HTML")
    r.add_argument("input")
    r.add_argument("output")
    r.add_argument("--title", default=None)
    r.add_argument("--mathjax", default=None)
    r.add_argument("--mathjax-mode", default=None, choices=["inline", "link", "cdn", "none"],
                   help="不指定时会询问；inline=内嵌(大但单文件)；link=外链同目录(小)；cdn=联网；none=不加载")
    r.add_argument("--notes", action="store_true", help="启用笔记抽屉（搜索/索引/导入导出）")
    r.add_argument("--no-fetch", action="store_true", help="引擎缺失时不自动下载")
    r.set_defaults(func=cmd_render)

    e = sub.add_parser("extract", help="PDF/PPTX -> 文本草稿")
    e.add_argument("input")
    e.add_argument("--out", required=True)
    e.add_argument("--dpi", type=int, default=125)
    e.add_argument("--images", action="store_true")
    e.add_argument("--ocr", action="store_true")
    e.set_defaults(func=cmd_extract)

    k = sub.add_parser("pack", help="打包目录为 zip")
    k.add_argument("dir")
    k.add_argument("output")
    k.set_defaults(func=cmd_pack)

    h = sub.add_parser("hw", help="作业详解：逐题五段式报告（scaffold / render）")
    hsub = h.add_subparsers(dest="hwcmd", required=True)

    hs = hsub.add_parser("scaffold", help="生成作业详解骨架")
    hs.add_argument("output")
    hs.add_argument("--title", default="作业详解")
    hs.add_argument("--course", default="")
    hs.add_argument("--date", default="")
    hs.add_argument("--problems", default="", help="逗号分隔的题目名，如 'P1 不动点,P2 牛顿'")
    hs.add_argument("--count", type=int, default=1, help="未给 --problems 时生成的题目数")
    hs.set_defaults(func=cmd_hw_scaffold)

    hr = hsub.add_parser("render", help="渲染作业详解为 HTML")
    hr.add_argument("input")
    hr.add_argument("output")
    hr.add_argument("--title", default=None)
    hr.add_argument("--mathjax", default=None)
    hr.add_argument("--mathjax-mode", default=None, choices=["inline", "link", "cdn", "none"],
                    help="不指定时会询问；inline=内嵌(大但单文件)；link=外链同目录(小)；cdn=联网；none=不加载")
    hr.add_argument("--notes", action="store_true", help="启用笔记抽屉")
    hr.add_argument("--no-fetch", action="store_true", help="引擎缺失时不自动下载")
    hr.set_defaults(func=cmd_hw_render)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
