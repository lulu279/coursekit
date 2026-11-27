#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 GitHub Pages 演示站点：examples/demo.md -> _site/index.html（link 模式）。

link 模式下 HTML 约 100 KB，引擎单独一份，适合网页托管。
"""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coursekit import assets  # noqa: E402
from coursekit import render as core_render  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="_site")
    a = ap.parse_args()

    site = Path(a.site)
    site.mkdir(parents=True, exist_ok=True)

    mj = assets.ensure()
    md = (ROOT / "examples" / "demo.md").read_text(encoding="utf-8")
    html = core_render.convert(md, "coursekit demo", str(mj), notes=True, mathjax_mode="link")
    (site / "index.html").write_text(html, encoding="utf-8")
    shutil.copyfile(mj, site / mj.name)
    (site / ".nojekyll").write_text("", encoding="utf-8")
    print("built: %s" % (site / "index.html"))


if __name__ == "__main__":
    main()
