from coursekit import render


def test_convert_contains_core_blocks():
    md = "# 标题\n\n正文 $a^2+b^2=c^2$。\n\n| A | B |\n|---|---|\n| 1 | 2 |\n"
    html = render.convert(md, "测试", None, notes=True, mathjax_mode="cdn")
    assert 'id="sidebar"' in html
    assert "note-drawer" in html
    assert "note-search" in html
    assert "<table>" in html
    assert "MathJax" in html


def test_svg_code_fence_embeds_raw_svg():
    md = "```svg\n<svg xmlns=\"http://www.w3.org/2000/svg\"><rect width=\"8\" height=\"8\"/></svg>\n```\n"
    html = render.convert(md, "t", None, mathjax_mode="none")
    assert '<figure class="figure">' in html
    assert "<svg" in html
    assert "&lt;svg" not in html


def test_notes_toggle_rendered():
    md = "## 一\n\n内容\n\n## 二\n\n内容\n"
    html = render.convert(md, "t", None, notes=True, mathjax_mode="none")
    assert html.count('class="note-toggle"') >= 2
    assert "note-panel" in html
