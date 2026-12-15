#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md2html_report.py — 轻量 Markdown -> 自包含 HTML 报告转换器（支持 LaTeX 数学渲染）

支持子集：
  标题(#~######)、分隔线(---)、代码块(```)、引用(>)、
  列表(- / 1.)、表格(| |)、**粗体**、*斜体*、`行内代码`、
  数学公式：$$...$$（块级）与 $...$（行内），交给 MathJax 渲染。

HTML 产物：单文件、内嵌 MathJax（tex-svg，离线可用、无需外部字体）、
自带左侧固定目录（h1/h2/h3）、响应式、打印样式。

用法：
  python3 tools/md2html_report.py 输入.md 输出.html "浏览器标题" [--mathjax path/to/tex-svg.js]
"""

import html as _html
import os
import re
import sys

MATH = []  # (kind, raw)   kind: 'display' | 'inline'


def esc(text):
    return _html.escape(text, quote=False)


def stash_math(text):
    """把数学片段取出，替换为占位符，避免被后续 HTML 转义与标记解析破坏。"""
    def repl_display(m):
        MATH.append(("display", m.group(1)))
        return "\x02%d\x02" % (len(MATH) - 1)

    def repl_inline(m):
        MATH.append(("inline", m.group(1)))
        return "\x02%d\x02" % (len(MATH) - 1)

    text = re.sub(r"\$\$(.+?)\$\$", repl_display, text, flags=re.S)
    text = re.sub(r"(?<!\$)\$([^$\n]+?)\$(?!\$)", repl_inline, text)
    return text


def restore_math(text):
    def repl(m):
        kind, raw = MATH[int(m.group(1))]
        # 转义 < > & 使其安全；MathJax 读取 DOM 文本得到原始 LaTeX
        return "$%s$" % esc(raw) if kind == "inline" else "$$%s$$" % esc(raw)
    return re.sub(r"\x02(\d+)\x02", repl, text)


def inline_esc(text):
    """行内标记：`code`、**bold**、*italic*。先保护行内代码，再转义 HTML。"""
    codes = []

    def _stash(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    text = re.sub(r"`([^`]+)`", _stash, text)
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^\s*][^*]*?)\*(?![\w*])", r"<em>\1</em>", text)
    for i, c in enumerate(codes):
        text = text.replace("\x00%d\x00" % i, "<code>%s</code>" % esc(c))
    return text


def render_inline(text):
    return restore_math(inline_esc(stash_math(text)))


def slugify(text, used):
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.strip().lower()).strip("-")
    if not s:
        s = "sec"
    base = s
    n = 1
    while s in used:
        n += 1
        s = "%s-%d" % (base, n)
    used.add(s)
    return s


def convert(md_text, title, mathjax_path=None, notes=False, mathjax_mode="inline"):
    global MATH
    MATH = []
    lines = md_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out = []
    toc = []
    used_ids = set()
    i = 0
    n = len(lines)

    def flush_table(rows):
        cells = []
        for r in rows:
            r = stash_math(r.strip())
            if r.startswith("|"):
                r = r[1:]
            if r.endswith("|"):
                r = r[:-1]
            cells.append([restore_math(inline_esc(c.strip())) for c in r.split("|")])
        if not cells:
            return
        header = cells[0]
        body = cells[1:]
        if body and all((c == "" or re.fullmatch(r":?-{2,}:?", c)) for c in body[0]):
            body = body[1:]
        out.append("<table>")
        out.append("<thead><tr>" + "".join("<th>%s</th>" % c for c in header) + "</tr></thead>")
        out.append("<tbody>")
        for row in body:
            out.append("<tr>" + "".join("<td>%s</td>" % c for c in row) + "</tr>")
        out.append("</tbody></table>")

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # 代码块（info 为 svg 时原样输出为内嵌图，其余按代码块转义）
        if stripped.startswith("```"):
            info = stripped[3:].strip().lower()
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            if info == "svg":
                out.append('<figure class="figure">%s</figure>' % "\n".join(buf))
            else:
                out.append("<pre><code>%s</code></pre>" % esc("\n".join(buf)))
            continue

        # 块级数学 $$...$$
        if stripped.startswith("$$"):
            buf = [stripped]
            if not (len(stripped) > 2 and stripped.endswith("$$")):
                j = i + 1
                while j < n:
                    buf.append(lines[j].strip())
                    if lines[j].strip().endswith("$$"):
                        break
                    j += 1
                i = j
            i += 1
            out.append('<div class="math-block">%s</div>' % esc("\n".join(buf)))
            continue

        # 分隔线
        if re.fullmatch(r"-{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            sid = slugify(text, used_ids)
            if level <= 3:
                toc.append((level, sid, text))
            if notes and level in (2, 3):
                out.append(
                    '<h%d id="%s" data-note-head="%s">%s'
                    '<button class="note-toggle" data-key="%s" title="做笔记" aria-label="做笔记">✎</button>'
                    '</h%d>' % (level, sid, sid, render_inline(text), sid, level)
                )
                out.append(
                    '<div class="note-panel" id="note-%s" data-key="%s" hidden>'
                    '<textarea class="note-area" id="note-area-%s" data-key="%s" rows="3" '
                    'placeholder="在此记录本节笔记（自动保存在本地浏览器）…"></textarea>'
                    '<div class="note-actions"><span class="note-status">笔记自动保存到本机浏览器</span>'
                    '<button class="note-clear" data-key="%s">清空本节</button></div>'
                    '</div>' % (sid, sid, sid, sid, sid)
                )
            else:
                out.append('<h%d id="%s">%s</h%d>' % (level, sid, render_inline(text), level))
            i += 1
            continue

        # 表格
        if stripped.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            flush_table(rows)
            continue

        # 引用
        if stripped.startswith(">"):
            buf = []
            while i < n and (lines[i].strip().startswith(">") or lines[i].strip() == ""):
                if lines[i].strip() == "":
                    if i + 1 < n and lines[i + 1].strip().startswith(">"):
                        i += 1
                        continue
                    break
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>%s</blockquote>" % "<br>".join(render_inline(b) for b in buf))
            continue

        # 列表
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            ordered = re.match(r"^\s*\d+\.\s+", line) is not None
            tag = "ol" if ordered else "ul"
            items = []
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                content = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                items.append("<li>%s</li>" % render_inline(content.strip()))
                i += 1
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag))
            continue

        # 空行
        if stripped == "":
            i += 1
            continue

        # 普通段落
        buf = []
        while i < n and lines[i].strip() != "" and not re.match(
            r"^(#{1,6}\s|>|\||```|-{3,}$)", lines[i].strip()
        ) and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]) and not lines[i].strip().startswith("$$"):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % render_inline(" ".join(buf)))

    toc_html = []
    for level, sid, text in toc:
        toc_html.append('<a class="toc-l%d" href="#%s">%s</a>' % (level, sid, render_inline(text)))

    css = """
* { box-sizing: border-box; }
body { margin:0; font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",Roboto,Helvetica,Arial,sans-serif;
       color:#1f2430; background:#f6f7f9; line-height:1.8; }
#layout { display:flex; align-items:flex-start; }
#sidebar { width:310px; min-width:310px; height:100vh; overflow-y:auto; position:sticky; top:0;
           background:#1f2430; color:#cfd6e4; padding:20px 14px; }
#sidebar h2 { font-size:15px; color:#8fa3c8; margin:0 0 12px; letter-spacing:.5px; }
#sidebar a { display:block; color:#cfd6e4; text-decoration:none; font-size:13.5px;
             padding:4px 8px; border-radius:6px; }
#sidebar a:hover { background:#2c3446; color:#fff; }
#sidebar a.toc-l1 { font-weight:700; color:#fff; margin-top:12px; }
#sidebar a.toc-l2 { padding-left:18px; }
#sidebar a.toc-l3 { padding-left:32px; font-size:12.5px; color:#9fb0cf; }
#content { flex:1; max-width:980px; margin:0 auto; padding:36px 44px 80px; background:#fff; min-height:100vh; }
h1 { font-size:28px; border-bottom:3px solid #3b6ef6; padding-bottom:10px; }
h2 { font-size:23px; margin-top:2em; border-left:5px solid #3b6ef6; padding-left:12px; }
h3 { font-size:19px; margin-top:1.6em; color:#2a3550; }
h4 { font-size:16.5px; color:#374151; }
pre { background:#0f172a; color:#e2e8f0; padding:14px 16px; border-radius:10px; overflow-x:auto;
      font-family:"SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace; font-size:13.5px; line-height:1.65; }
code { font-family:"SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
       background:#eef1f7; padding:2px 6px; border-radius:5px; font-size:90%; color:#b0006a; }
pre code { background:none; padding:0; color:inherit; }
blockquote { border-left:4px solid #9db4e8; background:#eef3ff; margin:1em 0; padding:12px 18px;
             border-radius:0 8px 8px 0; color:#33415c; }
hr { border:none; border-top:1px dashed #c3cad6; margin:2em 0; }
table { border-collapse:collapse; width:100%; margin:1em 0; font-size:14px; }
th, td { border:1px solid #d7dce6; padding:8px 10px; text-align:left; vertical-align:top; }
th { background:#eef1f7; font-weight:700; }
tr:nth-child(even) td { background:#fafbfd; }
ul, ol { padding-left:26px; }
li { margin:.25em 0; }
strong { color:#b0006a; }
        .math-block { display:block; text-align:center; overflow-x:auto; padding:6px 0; }
        figure.figure { margin:1.2em 0; text-align:center; }
        figure.figure svg { max-width:100%; height:auto; }
/* LaTeX 数学：滚动保护 + 统一字号 */
mjx-container { overflow-x:auto; overflow-y:hidden; max-width:100%; }
mjx-container[display="true"] { margin:.5em 0 !important; }
@media (max-width:820px){
  #layout { display:block; }
  #sidebar { position:relative; width:100%; min-width:0; height:auto; }
  #content { padding:22px 16px 60px; }
}
/* ===== 笔记功能 ===== */
#note-toolbar { position:fixed; top:14px; right:18px; z-index:50; display:flex; gap:8px; align-items:center;
  background:rgba(23,32,58,.94); color:#dfe7fb; padding:8px 12px; border-radius:999px;
  box-shadow:0 6px 18px rgba(10,20,40,.25); font-size:13px; }
#note-toolbar button { border:0; border-radius:999px; padding:6px 12px; cursor:pointer;
  background:#3b6ef6; color:#fff; font-size:12.5px; font-weight:700; }
#note-toolbar button:hover { background:#2f5fd0; }
#note-toolbar #note-clearall { background:#5a6577; }
#note-count { opacity:.9; }
.note-toggle { margin-left:10px; border:1px solid #c9d6f2; background:#eef3ff; color:#2f5fd0;
  border-radius:8px; padding:2px 10px; font-size:14px; cursor:pointer; vertical-align:middle; }
.note-toggle:hover { background:#dfe9ff; }
.has-note::after { content:"●"; color:#1f7a54; font-size:12px; margin-left:6px; vertical-align:super; }
.note-panel { margin:6px 0 14px 16px; padding:10px 12px; background:#fffdf3;
  border:1px dashed #e6cf8a; border-radius:10px; }
.note-area { width:100%; min-height:92px; resize:vertical; border:1px solid #e6d9ae; border-radius:8px;
  padding:10px 12px; font-size:14px; line-height:1.7; font-family:inherit; background:#fffef9; color:#3a3320; }
.note-area:focus { outline:2px solid #e0b84a; }
.note-actions { display:flex; justify-content:space-between; align-items:center; margin-top:6px;
  font-size:12px; color:#8a7a45; }
.note-clear { border:0; background:none; color:#a3262e; cursor:pointer; font-size:12px; font-weight:700; }
@media print { #note-toolbar, .note-toggle, .note-actions { display:none !important; } }
@media (max-width:820px){ #note-toolbar { top:auto; bottom:12px; right:12px; } }
/* ========== 笔记增强：抽屉 / 索引 / 搜索 / 导入导出 ========== */
#note-fab { position:fixed; right:20px; bottom:22px; z-index:998; display:flex; align-items:center; gap:8px;
  background:#1f7a54; color:#fff; border:0; border-radius:999px; padding:10px 16px; font-size:14px; font-weight:700;
  cursor:pointer; box-shadow:0 8px 22px rgba(20,60,40,.3); }
#note-fab:hover { background:#186346; }
#note-fab .badge { background:#fff; color:#1f7a54; border-radius:999px; padding:1px 8px; font-size:12px; font-weight:800; }
#note-backdrop { position:fixed; inset:0; background:rgba(15,23,42,.35); z-index:999; opacity:0;
  pointer-events:none; transition:opacity .2s; }
#note-backdrop.show { opacity:1; pointer-events:auto; }
#note-drawer { position:fixed; top:0; right:0; height:100vh; width:420px; max-width:94vw; background:#fff;
  z-index:1000; display:flex; flex-direction:column; transform:translateX(102%); transition:transform .25s ease;
  box-shadow:-12px 0 40px rgba(15,25,50,.2); border-left:1px solid #e3e8f2; }
#note-drawer.open { transform:translateX(0); }
#note-drawer header { display:flex; align-items:center; justify-content:space-between; padding:14px 16px;
  border-bottom:1px solid #eef1f7; }
#note-drawer header .nd-title { font-size:17px; font-weight:800; color:#1f2430; }
#note-drawer header .nd-sub { font-size:12px; color:#7b869b; font-weight:400; margin-left:8px; }
#note-close { border:0; background:#f1f4fa; width:32px; height:32px; border-radius:8px; font-size:18px;
  cursor:pointer; color:#5b6577; line-height:1; }
#note-close:hover { background:#e3e9f5; color:#1f2430; }
.nd-search { padding:10px 14px; border-bottom:1px solid #eef1f7; position:relative; }
#note-search { width:100%; border:1px solid #d7dce6; border-radius:10px; padding:9px 34px 9px 12px;
  font-size:14px; outline:none; background:#fbfcff; }
#note-search:focus { border-color:#3b6ef6; box-shadow:0 0 0 3px rgba(59,110,246,.12); }
.nd-search .nd-kbd { position:absolute; right:22px; top:19px; font-size:11px; color:#9aa6bd;
  border:1px solid #d7dce6; border-radius:5px; padding:1px 5px; background:#fff; }
.nd-tabs { display:flex; gap:6px; padding:8px 14px; border-bottom:1px solid #eef1f7; }
.nd-tabs button { flex:1; border:1px solid #d7dce6; background:#fff; color:#5b6577; border-radius:8px;
  padding:6px 8px; font-size:13px; cursor:pointer; font-weight:600; }
.nd-tabs button.active { background:#3b6ef6; border-color:#3b6ef6; color:#fff; }
#note-index { list-style:none; margin:0; padding:10px 12px 80px; overflow-y:auto; flex:1; }
.nd-item { border:1px solid #e6eaf3; border-radius:10px; padding:10px 12px; margin:8px 0; background:#fcfdff;
  transition:border-color .15s, box-shadow .15s; }
.nd-item:hover { border-color:#c8d5f2; box-shadow:0 3px 10px rgba(30,60,140,.06); }
.nd-item.lv3 { margin-left:16px; }
.nd-item.lv2 { margin-left:0; }
.nd-row { display:flex; align-items:baseline; justify-content:space-between; gap:8px; }
.nd-item-title { font-size:14px; font-weight:700; color:#22345c; line-height:1.5; word-break:break-word; }
.nd-item.lv3 .nd-item-title { font-size:13px; font-weight:600; }
.nd-meta { font-size:11px; color:#9aa6bd; white-space:nowrap; }
.nd-preview { font-size:12.5px; color:#5b6577; margin-top:4px; line-height:1.6; max-height:3.2em; overflow:hidden;
  display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; }
.nd-empty { color:#b0b8c8; font-style:italic; }
.nd-item-actions { display:flex; gap:6px; margin-top:8px; }
.nd-item-actions button { border:1px solid #d7dce6; background:#fff; color:#3a4a6b; border-radius:7px;
  padding:3px 10px; font-size:12px; cursor:pointer; }
.nd-item-actions button:hover { background:#eef3ff; border-color:#b9cdf5; color:#1d3fa0; }
.nd-item-actions button[data-act="del"]:hover { background:#fdecee; border-color:#f3cbd0; color:#a3262e; }
.nd-item-actions button[data-act="jump"] { background:#eef3ff; border-color:#c9d8ff; color:#1d3fa0; font-weight:600; }
.nd-item mark { background:#fff2a8; color:inherit; border-radius:3px; padding:0 2px; }
#note-drawer footer { border-top:1px solid #eef1f7; padding:10px 14px; display:flex; align-items:center;
  justify-content:space-between; gap:8px; background:#fbfcff; }
#note-drawer footer .nd-count { font-size:12px; color:#7b869b; }
#note-drawer footer .nd-btns { display:flex; gap:6px; flex-wrap:wrap; }
#note-drawer footer button { border:0; border-radius:8px; padding:7px 11px; font-size:12.5px; font-weight:700;
  cursor:pointer; background:#3b6ef6; color:#fff; }
#note-drawer footer button.ghost { background:#eef1f7; color:#3a4a6b; }
#note-drawer footer button.danger { background:#fdecee; color:#a3262e; }
#note-drawer footer button:hover { filter:brightness(.96); }
.nd-empty-state { text-align:center; color:#8b96ab; font-size:13px; padding:30px 14px; line-height:1.8; }
.nd-empty-state b { display:block; font-size:15px; color:#5b6577; margin-bottom:4px; }
#note-toast { position:fixed; left:50%; bottom:30px; transform:translateX(-50%) translateY(20px);
  background:#1f2430; color:#fff; padding:9px 16px; border-radius:999px; font-size:13px; z-index:1100;
  opacity:0; pointer-events:none; transition:all .25s; }
#note-toast.show { opacity:1; transform:translateX(-50%) translateY(0); }
@keyframes ndFlash { 0%{background:#fff7d1;} 100%{background:transparent;} }
.flash { animation:ndFlash 1.6s ease; border-radius:6px; }
@media (max-width:900px){ #note-drawer { width:100%; max-width:100%; } #note-fab { right:14px; bottom:14px; } }
@media print { #note-fab, #note-drawer, #note-backdrop, #note-toast { display:none !important; } }
@media print {
  #sidebar { display:none; }
  #content { max-width:none; padding:0; }
  pre { background:#f2f2f2; color:#111; border:1px solid #ccc; }
}
"""

    _cfg = (
        '<script>window.MathJax={tex:{inlineMath:[["$","$"]],displayMath:[["$$","$$"]],'
        'processEscapes:true,tags:"none"},svg:{fontCache:"global"},'
        'options:{skipHtmlTags:["script","noscript","style","textarea","pre","code"]}};</script>'
    )
    _cdn = ('<script src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js" '
            'id="MathJax-script" async></script>')
    if mathjax_mode == "none":
        mathjax_html = ""
    elif mathjax_mode == "cdn":
        mathjax_html = _cfg + "\n" + _cdn
    elif mathjax_mode == "link":
        rel = os.path.basename(mathjax_path) if mathjax_path else "mathjax-tex-svg.js"
        mathjax_html = _cfg + '\n<script src="%s"></script>' % rel
    elif mathjax_path and os.path.exists(mathjax_path):
        with open(mathjax_path, "r", encoding="utf-8") as f:
            mj = f.read()
        mathjax_html = _cfg + "\n<script>%s</script>" % mj
    else:
        mathjax_html = _cfg + "\n" + _cdn

    notes_html = ""
    if notes:
        notes_html = r"""<div id="note-toolbar">
  <span id="note-count">暂无笔记</span>
  <button id="note-export">导出笔记</button>
  <button id="note-clearall">清除全部</button>
</div>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var PREFIX='num-notes:';
  var areas=Array.prototype.slice.call(document.querySelectorAll('.note-area'));
  var countEl=document.getElementById('note-count');
  function keyOf(a){ return PREFIX + a.getAttribute('data-key'); }
  function headOf(a){ return document.querySelector('[data-note-head="'+a.getAttribute('data-key')+'"]'); }
  function refresh(){
    var n=0;
    areas.forEach(function(a){ if(a.value.trim()) n++; });
    if(countEl) countEl.textContent = n ? ('已记 '+n+' 节') : '暂无笔记';
  }
  areas.forEach(function(a){
    var saved=localStorage.getItem(keyOf(a));
    if(saved) a.value=saved;
    var head=headOf(a);
    if(a.value.trim() && head) head.classList.add('has-note');
    a.addEventListener('input',function(){
      var k=keyOf(a);
      if(a.value.trim()){ localStorage.setItem(k,a.value); if(head) head.classList.add('has-note'); }
      else { localStorage.removeItem(k); if(head) head.classList.remove('has-note'); }
      refresh();
    });
  });
  Array.prototype.slice.call(document.querySelectorAll('.note-toggle')).forEach(function(b){
    b.addEventListener('click',function(){
      var p=document.getElementById('note-'+b.getAttribute('data-key'));
      if(p){ p.hidden=!p.hidden; if(!p.hidden){ var t=p.querySelector('.note-area'); if(t) t.focus(); } }
    });
  });
  Array.prototype.slice.call(document.querySelectorAll('.note-clear')).forEach(function(b){
    b.addEventListener('click',function(){
      var t=document.getElementById('note-area-'+b.getAttribute('data-key'));
      if(t){ t.value=''; t.dispatchEvent(new Event('input')); }
    });
  });
  var exp=document.getElementById('note-export');
  if(exp) exp.addEventListener('click',function(){
    var md='# 数值分析笔记\n\n';
    var any=false;
    areas.forEach(function(a){
      if(a.value.trim()){
        any=true;
        var panel=a.closest('.note-panel');
        var head=panel ? panel.previousElementSibling : null;
        var title=head ? head.textContent.replace('✎','').trim() : a.getAttribute('data-key');
        md += '## '+title+'\n\n'+a.value.trim()+'\n\n';
      }
    });
    if(!any){ alert('还没有任何笔记。'); return; }
    var blob=new Blob([md],{type:'text/markdown;charset=utf-8'});
    var url=URL.createObjectURL(blob);
    var link=document.createElement('a');
    link.href=url; link.download='数值分析笔记.md';
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); },1200);
  });
  var clr=document.getElementById('note-clearall');
  if(clr) clr.addEventListener('click',function(){
    if(!confirm('确定清除所有笔记？此操作不可恢复。')) return;
    areas.forEach(function(a){
      a.value='';
      localStorage.removeItem(keyOf(a));
      var head=headOf(a);
      if(head) head.classList.remove('has-note');
    });
    refresh();
  });
  refresh();
});
</script>"""

    if notes:
        notes_html = r"""<button id="note-fab" title="打开笔记（Ctrl+K）">📝 <span>笔记</span><span class="badge" id="note-fab-count">0</span></button>
<div id="note-backdrop"></div>
<aside id="note-drawer" aria-hidden="true" aria-label="笔记面板">
  <header>
    <div><span class="nd-title">笔记</span><span class="nd-sub">搜索 · 索引 · 导入导出</span></div>
    <button id="note-close" title="关闭（Esc）">×</button>
  </header>
  <div class="nd-search">
    <input id="note-search" type="search" placeholder="搜索标题或笔记内容…（Ctrl+K）" autocomplete="off">
    <span class="nd-kbd">Ctrl K</span>
  </div>
  <div class="nd-tabs">
    <button data-tab="notes" class="active">仅看有笔记</button>
    <button data-tab="all">全部章节</button>
  </div>
  <ul id="note-index"></ul>
  <footer>
    <span class="nd-count" id="note-count">暂无笔记</span>
    <div class="nd-btns">
      <button id="note-export-md" title="导出 Markdown">导出 MD</button>
      <button id="note-export-json" class="ghost" title="导出 JSON（可备份或导入）">导出 JSON</button>
      <button id="note-import" class="ghost" title="从 JSON 导入">导入</button>
      <button id="note-clearall" class="danger" title="清空全部笔记">清空</button>
      <input type="file" id="note-import-file" accept="application/json,.json" hidden>
    </div>
  </footer>
</aside>
<div id="note-toast" role="status"></div>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var PREFIX='num-notes:';
  var docTitle=(document.title||'数值分析').trim();
  var heads=Array.prototype.slice.call(document.querySelectorAll('[data-note-head]'));
  var items=heads.map(function(h){
    var id=h.getAttribute('data-note-head');
    return {id:id, level:parseInt(h.tagName.charAt(1),10), title:h.textContent.replace('✎','').trim(), el:h};
  });
  var state={tab:'notes', query:''};
  var drawer=document.getElementById('note-drawer');
  var backdrop=document.getElementById('note-backdrop');
  var search=document.getElementById('note-search');
  var indexEl=document.getElementById('note-index');
  var toastEl=document.getElementById('note-toast');

  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function escRe(s){ return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); }
  function areaOf(id){ return document.getElementById('note-area-'+id); }
  function panelOf(id){ return document.getElementById('note-'+id); }
  function load(id){
    var raw=localStorage.getItem(PREFIX+id);
    if(!raw) return {text:'',updated:0};
    if(raw.charAt(0)==='{'){ try{ var o=JSON.parse(raw); return {text:o.text||'', updated:o.updated||0}; }catch(e){} }
    return {text:raw, updated:0};
  }
  function save(id,text){
    if(text && text.trim()) localStorage.setItem(PREFIX+id, JSON.stringify({text:text, updated:Date.now()}));
    else localStorage.removeItem(PREFIX+id);
  }
  function relTime(ts){
    if(!ts) return '';
    var d=Date.now()-ts;
    if(d<60000) return '刚刚';
    if(d<3600000) return Math.floor(d/60000)+' 分钟前';
    if(d<86400000) return Math.floor(d/3600000)+' 小时前';
    var dt=new Date(ts);
    return (dt.getMonth()+1)+'/'+dt.getDate()+' '+dt.getHours()+':'+('0'+dt.getMinutes()).slice(-2);
  }
  function chars(s){ return (s||'').replace(/\s/g,'').length; }
  function hl(s, words){
    var out=esc(s);
    words.forEach(function(w){
      if(!w) return;
      try{ out=out.replace(new RegExp('('+escRe(esc(w))+')','gi'),'<mark>$1</mark>'); }catch(e){}
    });
    return out;
  }
  function noteCount(){ var n=0; items.forEach(function(it){ if(load(it.id).text.trim()) n++; }); return n; }
  function toast(msg){ if(!toastEl) return; toastEl.textContent=msg; toastEl.classList.add('show');
    clearTimeout(toastEl._t); toastEl._t=setTimeout(function(){ toastEl.classList.remove('show'); },1800); }
  function updateBadges(){
    var n=noteCount();
    var fb=document.getElementById('note-fab-count'); if(fb) fb.textContent=n;
    var c=document.getElementById('note-count'); if(c) c.textContent = n? ('已记 '+n+' / '+items.length+' 节') : ('共 '+items.length+' 节 · 暂无笔记');
    items.forEach(function(it){ var h=it.el; if(!h) return; if(load(it.id).text.trim()) h.classList.add('has-note'); else h.classList.remove('has-note'); });
  }
  function render(){
    var q=state.query.trim().toLowerCase();
    var words=q? q.split(/\s+/):[];
    var rows=[];
    items.forEach(function(it){
      var n=load(it.id);
      var hay=(it.title+' '+(n.text||'')).toLowerCase();
      if(state.tab==='notes' && !n.text.trim()) return;
      if(words.length && !words.every(function(w){ return hay.indexOf(w)>=0; })) return;
      rows.push({it:it, n:n});
    });
    if(!rows.length){
      indexEl.innerHTML='<div class="nd-empty-state"><b>'+(q?'没有匹配的笔记':'还没有笔记')+'</b>'+
        (q?'试试其它关键词，或切换到“全部章节”。':'点击正文标题旁的 ✎ 开始记录，内容会自动保存。')+'</div>';
    } else {
      indexEl.innerHTML=rows.map(function(r){ return '<li class="nd-item lv'+r.it.level+'" data-id="'+r.it.id+'">'+
        '<div class="nd-row"><span class="nd-item-title">'+hl(r.it.title,words)+'</span>'+
        '<span class="nd-meta">'+(r.n.text.trim()? (chars(r.n.text)+' 字 · '+relTime(r.n.updated)) : '')+'</span></div>'+
        '<div class="nd-preview">'+(r.n.text.trim()? hl(r.n.text.slice(0,160)+(r.n.text.length>160?'…':''),words) : '<span class="nd-empty">尚未记笔记</span>')+'</div>'+
        '<div class="nd-item-actions">'+
          '<button data-act="jump" data-id="'+r.it.id+'">定位</button>'+
          '<button data-act="edit" data-id="'+r.it.id+'">编辑</button>'+
          (r.n.text.trim()? '<button data-act="del" data-id="'+r.it.id+'">删除</button>':'')+
        '</div></li>'; }).join('');
    }
  }
  function openDrawer(){ drawer.classList.add('open'); backdrop.classList.add('show');
    drawer.setAttribute('aria-hidden','false'); render(); }
  function closeDrawer(){ drawer.classList.remove('open'); backdrop.classList.remove('show');
    drawer.setAttribute('aria-hidden','true'); }
  function jumpTo(id, edit){
    var it=items.filter(function(x){ return x.id===id; })[0];
    var p=panelOf(id); if(p) p.hidden=false;
    if(edit){ var a=areaOf(id); if(a) setTimeout(function(){ a.focus(); },260); }
    closeDrawer();
    if(it && it.el){ it.el.scrollIntoView({behavior:'smooth', block:'center'});
      it.el.classList.add('flash'); setTimeout(function(){ it.el.classList.remove('flash'); },1600); }
  }
  function download(content,name,type){
    var blob=new Blob([content],{type:type+';charset=utf-8'});
    var url=URL.createObjectURL(blob);
    var a=document.createElement('a'); a.href=url; a.download=name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); },1200);
  }
  Array.prototype.slice.call(document.querySelectorAll('.note-area')).forEach(function(a){
    var id=a.getAttribute('data-key');
    var n=load(id); if(n.text) a.value=n.text;
    a.addEventListener('input', function(){
      save(id, a.value);
      updateBadges();
      clearTimeout(a._t); a._t=setTimeout(render, 350);
    });
  });
  var fab=document.getElementById('note-fab'); if(fab) fab.addEventListener('click', openDrawer);
  var closeBtn=document.getElementById('note-close'); if(closeBtn) closeBtn.addEventListener('click', closeDrawer);
  if(backdrop) backdrop.addEventListener('click', closeDrawer);
  if(search) search.addEventListener('input', function(){ state.query=this.value; render(); });
  Array.prototype.slice.call(document.querySelectorAll('.nd-tabs button')).forEach(function(b){
    b.addEventListener('click', function(){
      state.tab=b.getAttribute('data-tab');
      Array.prototype.slice.call(document.querySelectorAll('.nd-tabs button')).forEach(function(x){ x.classList.remove('active'); });
      b.classList.add('active'); render();
    });
  });
  if(indexEl) indexEl.addEventListener('click', function(e){
    var b=e.target.closest('button[data-act]'); if(!b) return;
    var id=b.getAttribute('data-id'); var act=b.getAttribute('data-act');
    if(act==='jump') jumpTo(id,false);
    else if(act==='edit') jumpTo(id,true);
    else if(act==='del'){
      if(!confirm('删除该节的笔记？此操作不可恢复。')) return;
      var a=areaOf(id); if(a){ a.value=''; a.dispatchEvent(new Event('input')); }
      save(id,''); updateBadges(); render(); toast('已删除该节笔记');
    }
  });
  Array.prototype.slice.call(document.querySelectorAll('.note-toggle')).forEach(function(b){
    b.addEventListener('click', function(){
      var p=panelOf(b.getAttribute('data-key'));
      if(p){ p.hidden=!p.hidden; if(!p.hidden){ var a=p.querySelector('.note-area'); if(a) a.focus(); } }
    });
  });
  Array.prototype.slice.call(document.querySelectorAll('.note-clear')).forEach(function(b){
    b.addEventListener('click', function(){
      var a=areaOf(b.getAttribute('data-key'));
      if(a){ a.value=''; a.dispatchEvent(new Event('input')); }
    });
  });
  var emd=document.getElementById('note-export-md');
  if(emd) emd.addEventListener('click', function(){
    var parts=['# '+docTitle+' 笔记',''];
    var cnt=0;
    items.forEach(function(it){
      var n=load(it.id);
      if(n.text.trim()){
        cnt++;
        parts.push('## '+it.title,'',n.text.trim(),'');
        if(n.updated) parts.push('> 更新于 '+new Date(n.updated).toLocaleString(),'');
      }
    });
    if(!cnt){ toast('还没有笔记可导出'); return; }
    download(parts.join('\n'), docTitle+'-笔记.md', 'text/markdown');
    toast('已导出 '+cnt+' 条笔记（Markdown）');
  });
  var ejson=document.getElementById('note-export-json');
  if(ejson) ejson.addEventListener('click', function(){
    var obj={title:docTitle, exportedAt:new Date().toISOString(), notes:{}};
    var cnt=0;
    items.forEach(function(it){
      var n=load(it.id);
      if(n.text.trim()){ cnt++; obj.notes[it.id]={title:it.title, text:n.text, updated:n.updated}; }
    });
    if(!cnt){ toast('还没有笔记可导出'); return; }
    download(JSON.stringify(obj,null,2), docTitle+'-笔记.json', 'application/json');
    toast('已导出 '+cnt+' 条笔记（JSON）');
  });
  var impBtn=document.getElementById('note-import');
  var impFile=document.getElementById('note-import-file');
  if(impBtn && impFile){
    impBtn.addEventListener('click', function(){ impFile.click(); });
    impFile.addEventListener('change', function(){
      var f=impFile.files && impFile.files[0]; if(!f) return;
      var reader=new FileReader();
      reader.onload=function(){
        try{
          var data=JSON.parse(String(reader.result));
          var notes=data.notes||data;
          var n=0;
          Object.keys(notes).forEach(function(id){
            var rec=notes[id];
            var text=(rec && typeof rec==='object')? (rec.text||'') : String(rec||'');
            if(!text.trim()) return;
            var a=areaOf(id); if(!a) return;
            a.value=text; a.dispatchEvent(new Event('input')); n++;
          });
          updateBadges(); render(); toast('已导入 '+n+' 条笔记');
        }catch(err){ toast('导入失败：JSON 格式不正确'); }
      };
      reader.readAsText(f);
      impFile.value='';
    });
  }
  var clr=document.getElementById('note-clearall');
  if(clr) clr.addEventListener('click', function(){
    if(!confirm('确定清空全部笔记？此操作不可恢复。')) return;
    items.forEach(function(it){ save(it.id,''); var a=areaOf(it.id); if(a) a.value=''; });
    updateBadges(); render(); toast('已清空全部笔记');
  });
  document.addEventListener('keydown', function(e){
    if((e.ctrlKey||e.metaKey) && (e.key==='k' || e.key==='K')){ e.preventDefault(); openDrawer(); if(search){ search.focus(); search.select(); } }
    if(e.key==='Escape'){ closeDrawer(); }
  });
  updateBadges(); render();
});
</script>"""

    body = "".join(out)
    html_doc = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{mathjax}
<style>{css}</style>
</head>
<body>
{notes_html}
<div id="layout">
<nav id="sidebar">
<h2>目录</h2>
{toc}
</nav>
<main id="content">
{body}
</main>
</div>
</body>
</html>
""".format(title=esc(title), mathjax=mathjax_html, css=css, toc="".join(toc_html), body=body, notes_html=notes_html)
    return html_doc


def main():
    args = [a for a in sys.argv[1:]]
    mathjax_path = None
    notes = False
    if "--notes" in args:
        args.remove("--notes")
        notes = True
    if "--mathjax" in args:
        k = args.index("--mathjax")
        if k + 1 < len(args):
            mathjax_path = args[k + 1]
        del args[k:k + 2]
    if len(args) < 2:
        print("用法: python3 tools/md2html_report.py 输入.md 输出.html [浏览器标题] [--mathjax path]")
        sys.exit(1)
    src = args[0]
    dst = args[1]
    title = args[2] if len(args) > 2 else os.path.splitext(os.path.basename(dst))[0]
    with open(src, "r", encoding="utf-8") as f:
        md_text = f.read()
    html_doc = convert(md_text, title, mathjax_path, notes=notes)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("已生成: %s (%d 字节)" % (dst, len(html_doc.encode("utf-8"))))


if __name__ == "__main__":
    main()
