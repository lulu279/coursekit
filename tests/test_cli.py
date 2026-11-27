import subprocess
import sys


def test_scaffold_creates_sections(tmp_path):
    out = tmp_path / "report.md"
    cmd = [sys.executable, "-m", "coursekit", "scaffold", str(out),
           "--title", "测试汇报", "--sections", "定义,计算"]
    subprocess.run(cmd, check=True)
    text = out.read_text(encoding="utf-8")
    assert "## 1" in text and "## 2" in text
    assert "定义" in text and "计算" in text


def test_fetch_help_exists():
    cmd = [sys.executable, "-m", "coursekit", "fetch", "--help"]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True)
    assert r.returncode == 0
    assert "fetch" in r.stdout or "--dest" in r.stdout


def test_render_produces_html(tmp_path):
    md = tmp_path / "in.md"
    md.write_text("# 标题\n\n正文 $a^2$。\n", encoding="utf-8")
    out = tmp_path / "out.html"
    cmd = [sys.executable, "-m", "coursekit", "render", str(md), str(out),
           "--notes", "--mathjax-mode", "none"]
    subprocess.run(cmd, check=True)
    html = out.read_text(encoding="utf-8")
    assert "note-drawer" in html and 'id="sidebar"' in html
