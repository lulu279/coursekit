import subprocess
import sys

from coursekit import hw


def test_build_markdown_contains_five_sections():
    md = hw.build_markdown("T", problems=["P1 不动点", "P2 牛顿"])
    assert "## P1 不动点" in md and "## P2 牛顿" in md
    assert "### 题目" in md and "### 核心知识点" in md
    assert "### 详细解答" in md and "### 易错提醒" in md
    assert "```svg" in md


def test_render_embeds_svg_and_style():
    md = (
        "# T\n\n## P1\n\n### 题目\n\n文本 $a^2$。\n\n"
        "### 图解\n\n```svg\n"
        '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10"/></svg>\n'
        "```\n"
    )
    html = hw.render(md, "t", None, notes=True, mathjax_mode="none")
    assert '<figure class="figure">' in html
    assert "<svg" in html
    assert "作业详解（hw）增强样式" in html


def test_hw_cli_scaffold(tmp_path):
    out = tmp_path / "hw.md"
    cmd = [sys.executable, "-m", "coursekit", "hw", "scaffold", str(out),
           "--title", "T", "--problems", "P1 主题,P2 主题"]
    subprocess.run(cmd, check=True)
    text = out.read_text(encoding="utf-8")
    assert "## P1 主题" in text and "### 题目" in text and "```svg" in text


def test_hw_cli_render(tmp_path):
    md = tmp_path / "in.md"
    md.write_text("# T\n\n## P1\n\n### 题目\n\nx\n", encoding="utf-8")
    out = tmp_path / "out.html"
    cmd = [sys.executable, "-m", "coursekit", "hw", "render", str(md), str(out),
           "--mathjax-mode", "none"]
    subprocess.run(cmd, check=True)
    assert "<html" in out.read_text(encoding="utf-8")
