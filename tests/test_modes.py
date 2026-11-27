import os

import pytest

from coursekit import assets, render


def test_none_mode_has_no_engine():
    html = render.convert("x $a$ y", "t", None, mathjax_mode="none")
    assert "MathJax" not in html


def test_cdn_mode_references_cdn():
    html = render.convert("x $a$ y", "t", None, mathjax_mode="cdn")
    assert "cdn.jsdelivr.net" in html


def test_link_mode_references_local_file():
    html = render.convert("x $a$ y", "t", None, mathjax_mode="link")
    assert 'src="mathjax-tex-svg.js"' in html


def test_inline_mode_embeds_engine():
    mj = assets.default_path()
    if not mj.exists():
        pytest.skip("MathJax 未下载：先运行 `coursekit fetch`")
    html = render.convert("x $a$ y", "t", str(mj), mathjax_mode="inline")
    assert len(html) > 1_000_000  # 内嵌引擎


def test_modes_differ_in_size():
    small = render.convert("x $a$ y", "t", None, mathjax_mode="link")
    assert len(small) < 200_000
    assert len(small) < len(render.convert("x $a$ y", "t", None, mathjax_mode="cdn"))
    assert os.path.exists == os.path.exists
