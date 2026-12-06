# -*- coding: utf-8 -*-
"""
md_to_epub.py — 剧集正文格式 → EPUB 3 电子书（含格式选项）

适配 screenwriting-master 强制的剧集正文格式：

    第X集《标题》                 → 分章
    本集…：…（人物/时长/主视角）  → 章头信息
    X-1 地点，日/夜，内/外         → 场标（行首带 ## 亦可）
    人物：…                      → 场次人物表
    ▲ 动作行                     → 描述（动作）
    【角色】（提示）：台词。        → 角色提示 + 括号提示 + 台词（省略【】，写作“角色（提示）：台词”亦可）
    【黑屏】/【本集完】            → 分隔标记

用法:
    py md_to_epub.py 第1集-*.md 第2集-*.md [-o 输出.epub] [格式选项]
    py md_to_epub.py --dir . [-o 输出.epub] [格式选项]

格式选项（对白与描述按【字号 + 颜色】区分；默认已区分，可逐项覆盖）:
    --preset {reader,print,mono}  主题预设（默认 reader）
    --dialogue-size 1.08em / --action-size 0.92em
    --dialogue-color inherit（默认色） / --action-color #5c5c5c
    --character-color inherit（默认色） / --paren-color #6a6a6a / --scene-color #333333
    --line-height 1.6 / --css 自定义.css
    --title / --author / --lang / --list-presets
    -o / --out 输出.epub

无第三方依赖（标准库 zipfile + 自写解析）。
退出码：0 成功 / 1 失败
"""
import argparse
import glob
import html
import os
import re
import sys
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTPUT_DIR = os.path.join(_SCRIPT_DIR, "output")

EPISODE_RE = re.compile(r"^第(\d+)集《([^》]+)》$")
SCENE_RE = re.compile(r"^(?:#{1,6}\s*)?(\d+)\s*-\s*(\d+)\s+(.+)$")
SCENE_MARK_RE = re.compile(r"^#{1,6}\s*")
CAST_RE = re.compile(r"^人物[：:]\s*(.+)$")
EPINFO_RE = re.compile(r"^本集[^：:【]*[：:]\s*(.+)$")
DIALOGUE_RE = re.compile(r"^(?:【([^】]+)】|\*\*([^*]+)\*\*)\s*(（[^）]*）)?\s*[：:]\s*(.*)$")
DIALOGUE_FLAT_RE = re.compile(r"^([^：:（▲#【】\s]{1,16})(（[^）]*）)?\s*[：:]\s*(.+)$")
SEP_RE = re.compile(r"^【([^】]+)】$")
UI_RE = re.compile(r"^【字幕[：:]\s*(.+?)】$")
ACTION_RE = re.compile(r"^▲\s*(.*)$")
TRANS_RE = re.compile(r"^>\s*(.+)$")
IMG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)$")

IMAGE_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
}


def esc(t):
    return html.escape(t, quote=False)


# ---------------------------------------------------------------- 格式系统（对白/描述 分字号·分颜色）
PRESETS = {
    # reader（默认）：对白用默认文字颜色、大字，描述小号中灰
    "reader": {
        "dialogue_color": "inherit",
        "action_color": "#5c5c5c",
        "character_color": "inherit",
        "paren_color": "#6a6a6a",
        "scene_color": "#333333",
    },
    # print：偏打印的高对比、低饱和
    "print": {
        "dialogue_color": "#000000",
        "action_color": "#333333",
        "character_color": "#000000",
        "paren_color": "#555555",
        "scene_color": "#111111",
    },
    # mono：灰度（墨水屏）——无彩色，仍按字号 + 灰阶区分
    "mono": {
        "dialogue_color": "#000000",
        "action_color": "#6b6b6b",
        "character_color": "#333333",
        "paren_color": "#666666",
        "scene_color": "#222222",
    },
}

DEFAULT_STYLE = {
    "dialogue_size": "1.08em",   # 对白字号
    "action_size": "0.92em",     # 描述（动作行）字号
    "line_height": "1.6",
}
DEFAULT_STYLE.update(PRESETS["reader"])

CSS_TEMPLATE = """\
/* 剧集正文 EPUB —— 对白与描述按字号+颜色区分（--preset / 逐项选项可覆盖） */
/* 对白 {{dialogue_size}} {{dialogue_color}} ｜ 描述 {{action_size}} {{action_color}} */
@page { margin: 1.4em; }
html { font-size: 100%; }
body { font-family: serif; line-height: {{line_height}}; margin: 0; padding: 0; }
h1.ep {
  font-family: sans-serif; font-size: 1.5em; font-weight: bold;
  text-align: center; margin: 1.6em 0 1.4em 0; padding-bottom: .4em;
  border-bottom: 2px solid #333;
}
h1.book { font-family: sans-serif; font-size: 1.9em; text-align: center; margin: 3.2em 0 .6em 0; }
p.author { text-align: center; font-size: 1.15em; color: #444; margin: 0 0 2em 0; }
p.metainfo { text-align: center; font-size: .92em; color: #777; margin: 0 0 1.2em 0; }
p.idea { text-align: center; font-size: .95em; color: #555; margin: 0 10% 2.5em 10%; }
p.scene {
  font-family: sans-serif; font-weight: bold; font-size: 1.02em; color: {{scene_color}};
  margin: 1.5em 0 .45em 0; padding: .18em .4em;
  border-left: 4px solid #666; background: #f2f2f2;
  page-break-after: avoid;
}
p.cast { font-size: .88em; color: #666; margin: 0 0 .8em .2em; }
.castlabel { font-family: sans-serif; color: #999; margin-right: .5em; }
p.action { font-size: {{action_size}}; color: {{action_color}}; margin: .9em 0; text-align: justify; }
p.character {
  font-family: sans-serif; font-weight: bold; color: {{character_color}};
  text-align: center; margin: .85em 0 0 0; page-break-after: avoid;
}
p.paren { font-size: {{action_size}}; color: {{action_color}}; margin: .55em 0; text-align: justify; text-indent: 2em; }
p.dialogue { font-size: {{dialogue_size}}; color: {{dialogue_color}}; margin: .15em 8% .75em 8%; text-align: justify; }
p.sep { text-align: center; font-family: sans-serif; font-size: .86em; color: #888; letter-spacing: .3em; margin: 1.1em 0; }
p.ui {
  text-align: center; font-family: monospace; font-size: .86em; color: #6b6b6b;
  border-top: 1px dotted #bbb; border-bottom: 1px dotted #bbb;
  padding: .12em 0; margin: .7em 22%; letter-spacing: .04em;
}
p.transition { font-family: sans-serif; font-weight: bold; text-align: right; margin: 1.4em 0; letter-spacing: .1em; }
figure.diagram { margin: 1.2em 0; text-align: center; page-break-inside: avoid; }
figure.diagram img { max-width: 100%; height: auto; display: block; margin: 0 auto; border: 1px solid #d8d8d8; }
figure.diagram figcaption { font-family: sans-serif; font-size: .84em; color: #666; margin-top: .35em; text-align: center; }
"""

FRONT_CSS = """\
section.front { margin: 0 0 1em 0; }
p.fh1 { font-family: sans-serif; font-size: 1.5em; font-weight: bold; text-align: center;
        margin: 1.6em 0 1.4em 0; padding-bottom: .4em; border-bottom: 2px solid #333; }
p.fh2 { font-family: sans-serif; font-size: 1.18em; font-weight: bold; margin: 1.8em 0 .5em 0; }
p.fh3 { font-family: sans-serif; font-size: 1.02em; font-weight: bold; margin: 1.2em 0 .4em 0; }
p.fp { margin: .7em 0; text-align: justify; text-indent: 2em; }
p.fli { margin: .45em 0 .45em 1.6em; text-align: justify; text-indent: -1em; }
table.front-table { border-collapse: collapse; width: 100%; margin: 1.1em 0 1.4em 0; font-size: .9em; }
table.front-table th, table.front-table td { border: 1px solid #c8c8c8; padding: .4em .55em; text-align: left; vertical-align: top; }
table.front-table th { background: #f2f2f2; font-weight: bold; font-family: sans-serif; }
table.front-table code { font-family: monospace; font-size: .95em; }
section.front code { font-family: monospace; font-size: .95em; }
strong { font-weight: bold; }
"""

CONTAINER_XML = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

XHTML_TPL = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN" lang="zh-CN">
<head>
  <meta charset="utf-8"/>
  <title>{title}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


# ---------------------------------------------------------------- 解析与渲染
def parse_frontmatter(text):
    if not text.startswith("---"):
        return {}, 0
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, 0
    meta = {}
    for line in lines[1:end]:
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip("\"'")
    return meta, end + 1


def split_episodes(text):
    """按 `第X集《标题》` 切成 [(序号, 标题, 正文行列表)]"""
    eps, cur, buf = [], None, []
    for line in text.splitlines():
        m = EPISODE_RE.match(line.strip())
        if m:
            if cur is not None:
                eps.append((cur[0], cur[1], buf))
            cur, buf = (m.group(1), m.group(2)), []
            continue
        if cur is None:
            continue
        buf.append(line)
    if cur is not None:
        eps.append((cur[0], cur[1], buf))
    return eps


def _register_image(img_path, alt, base_dir, image_map):
    """登记本地图片到 image_map，返回 <figure> HTML。"""
    resolved = img_path if os.path.isabs(img_path) else os.path.normpath(os.path.join(base_dir or ".", img_path))
    if not os.path.exists(resolved):
        return '<p class="action">[图片缺失: %s]</p>' % esc(img_path)
    ext = os.path.splitext(resolved)[1].lower()
    mime = IMAGE_MIME.get(ext, "image/png")
    fname = os.path.basename(resolved)
    href = "images/" + fname
    if href not in image_map:
        image_map[href] = (resolved, mime)
    cap = '<figcaption>%s</figcaption>' % esc(alt) if alt else ""
    return '<figure class="diagram"><img src="%s" alt="%s"/>%s</figure>' % (esc(href), esc(alt), cap)


def render_body(lines, base_dir=".", image_map=None):
    out, stats = [], {"scenes": 0, "dialogue": 0, "action": 0}
    image_map = image_map if image_map is not None else {}
    for raw in lines:
        s = raw.strip()
        if not s or s in ("---",):
            continue
        if s.startswith("<!--"):
            continue

        m = IMG_RE.match(s)
        if m:
            out.append(_register_image(m.group(2).strip(), m.group(1).strip(), base_dir, image_map))
            continue

        m = SCENE_RE.match(s)
        if m:
            stats["scenes"] += 1
            out.append('<p class="scene">%s</p>' % esc(SCENE_MARK_RE.sub("", s)))
            continue

        m = EPINFO_RE.match(s)
        if m:
            out.append('<p class="cast"><span class="castlabel">本集</span>%s</p>' % esc(m.group(1)))
            continue

        m = CAST_RE.match(s)
        if m:
            out.append('<p class="cast"><span class="castlabel">人物</span>%s</p>' % esc(m.group(1)))
            continue

        m = ACTION_RE.match(s)
        if m:
            stats["action"] += 1
            out.append('<p class="action">%s</p>' % esc(m.group(1)))
            continue

        m = UI_RE.match(s)
        if m:
            out.append('<p class="ui">%s</p>' % esc(m.group(1)))
            continue

        m = SEP_RE.match(s)
        if m:
            out.append('<p class="sep">%s</p>' % esc(m.group(1)))
            continue

        m = DIALOGUE_RE.match(s)
        if m:
            stats["dialogue"] += 1
            who = m.group(1) or m.group(2)
            paren, said = m.group(3), m.group(4)
            out.append('<p class="character">%s</p>' % esc(who))
            if said:
                out.append('<p class="dialogue">%s</p>' % esc((paren or "") + said))
            elif paren:
                out.append('<p class="action">%s</p>' % esc(paren))
            continue

        m = DIALOGUE_FLAT_RE.match(s)
        if m:
            stats["dialogue"] += 1
            who, paren, said = m.group(1), m.group(2), m.group(3)
            out.append('<p class="character">%s</p>' % esc(who))
            if said:
                out.append('<p class="dialogue">%s</p>' % esc((paren or "") + said))
            elif paren:
                out.append('<p class="action">%s</p>' % esc(paren))
            continue

        m = TRANS_RE.match(s)
        if m:
            out.append('<p class="transition">%s</p>' % esc(m.group(1)))
            continue

        out.append('<p class="action">%s</p>' % esc(s))
    return "\n".join(out), stats


def _front_inline(t):
    """前置页行内标记：加粗、行内代码、换行。标题/列表/段落/表格单元格通用。"""
    t = t.replace("<br/>", "\x01").replace("<br>", "\x01")
    t = esc(t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t.replace("\x01", "<br/>")


def _is_table_sep(s):
    """判断是否为 GFM 表格分隔行，如 |:---|:---:|---|。"""
    st = s.strip()
    if not st.startswith("|") or "-" not in st:
        return False
    cells = [c.strip() for c in st.strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def render_front(text, base_dir=".", image_map=None):
    """把 `01-*.md` 的 Markdown 渲染成前置页 XHTML（标题/段落/列表/表格/插图）。"""
    lines = text.splitlines()
    out = ['<section class="front">']
    image_map = image_map if image_map is not None else {}
    i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        if not s.strip() or s.strip() == "---":
            i += 1
            continue
        st = s.strip()
        m_img = IMG_RE.match(st)
        if m_img:
            out.append(_register_image(m_img.group(2).strip(), m_img.group(1).strip(), base_dir, image_map))
            i += 1
            continue
        if st.startswith("|") and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            header = [c.strip() for c in st.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append('<table class="front-table">')
            out.append("<thead><tr>" + "".join(
                "<th>%s</th>" % _front_inline(c) for c in header) + "</tr></thead>")
            out.append("<tbody>")
            for row in rows:
                out.append("<tr>" + "".join(
                    "<td>%s</td>" % _front_inline(c) for c in row) + "</tr>")
            out.append("</tbody></table>")
            continue
        if st.startswith("#"):
            lvl = len(st) - len(st.lstrip("#"))
            body_txt = st.lstrip("#").strip()
            cls = "fh1" if lvl <= 2 else ("fh2" if lvl == 3 else "fh3")
            out.append('<p class="%s">%s</p>' % (cls, _front_inline(body_txt)))
            i += 1
            continue
        if st.startswith(("- ", "* ")):
            out.append('<p class="fli">%s</p>' % _front_inline(st[2:]))
            i += 1
            continue
        out.append('<p class="fp">%s</p>' % _front_inline(st))
        i += 1
    out.append("</section>")
    return "\n".join(out)


def split_front(text):
    """按 Markdown 一级标题切前置页，返回 [(标题, 该节原文)]。"""
    secs, cur, buf = [], None, []
    for line in text.splitlines():
        st = line.strip()
        if st.startswith("# ") and not st.startswith("## "):
            if cur:
                secs.append((cur, "\n".join(buf)))
            cur, buf = st[2:].strip(), []
            continue
        if cur is None:
            continue
        if st == "---":
            continue
        buf.append(line)
    if cur:
        secs.append((cur, "\n".join(buf)))
    return secs


def normalize_color(value):
    """允许省略 # 的十六进制颜色，如 1a4a7a → #1a4a7a"""
    if value and re.fullmatch(r"[0-9a-fA-F]{3,8}", value):
        return "#" + value
    return value


def resolve_style(args):
    style = dict(DEFAULT_STYLE)
    style.update(PRESETS[args.preset])
    overrides = {
        "dialogue_size": args.dialogue_size,
        "action_size": args.action_size,
        "line_height": args.line_height,
        "dialogue_color": normalize_color(args.dialogue_color),
        "action_color": normalize_color(args.action_color),
        "character_color": normalize_color(args.character_color),
        "paren_color": normalize_color(args.paren_color),
        "scene_color": normalize_color(args.scene_color),
    }
    for k, v in overrides.items():
        if v:
            style[k] = v
    return style


def build_css(style, extra_css=""):
    css = CSS_TEMPLATE
    for k, v in style.items():
        css = css.replace("{{" + k + "}}", str(v))
    header = (
        "/* 格式摘要：对白 {dialogue_size} {dialogue_color} ｜ "
        "描述 {action_size} {action_color} ｜ 行距 {line_height} */\n"
    ).format(**style)
    css = header + css + "\n" + FRONT_CSS
    if extra_css:
        css += "\n/* ---- 自定义 CSS（--css 追加） ---- */\n" + extra_css + "\n"
    return css


def build(meta, eps_bodies, out_path, fronts, style, extra_css="", base_dir=".", backs=None):
    fronts = fronts or []
    backs = backs or []
    image_map = {}
    title = meta.get("title", "未命名剧本")
    author = meta.get("author", "")

    cover_bits = ['<h1 class="book">%s</h1>' % esc(title)]
    if author:
        cover_bits.append('<p class="author">%s</p>' % esc(author))
    mi = " / ".join(x for x in (meta.get("type"), meta.get("genre"), meta.get("runtime")) if x)
    if mi:
        cover_bits.append('<p class="metainfo">%s</p>' % esc(mi))
    if meta.get("controlling-idea"):
        cover_bits.append('<p class="idea">%s</p>' % esc(meta["controlling-idea"]))
    cover = XHTML_TPL.format(title=esc(title), body="\n".join(cover_bits))

    files = [("cover", "cover.xhtml", title, cover)]
    for fi, (f_title, f_text) in enumerate(fronts, start=1):
        f_href = "front%02d.xhtml" % fi
        f_body = render_front(f_text, base_dir=base_dir, image_map=image_map)
        f_html = '<h1 class="ep">%s</h1>\n%s' % (_front_inline(f_title), f_body)
        files.append(("front%02d" % fi, f_href, f_title, XHTML_TPL.format(title=esc(f_title), body=f_html)))
    total = {"scenes": 0, "dialogue": 0, "action": 0}
    for num, ep_title, body_lines in eps_bodies:
        href = "ep%02d.xhtml" % int(num)
        label = "第%s集《%s》" % (num, ep_title)
        body, st = render_body(body_lines, base_dir=base_dir, image_map=image_map)
        for k in total:
            total[k] += st[k]
        html_body = '<h1 class="ep">%s</h1>\n%s' % (esc(label), body)
        files.append(("ep%02d" % int(num), href, label, XHTML_TPL.format(title=esc(label), body=html_body)))

    for bi, (b_title, b_text) in enumerate(backs, start=1):
        b_href = "back%02d.xhtml" % bi
        b_body = render_front(b_text, base_dir=base_dir, image_map=image_map)
        b_html = '<h1 class="ep">%s</h1>\n%s' % (_front_inline(b_title), b_body)
        files.append(("back%02d" % bi, b_href, b_title, XHTML_TPL.format(title=esc(b_title), body=b_html)))

    nav_items = "\n".join(
        '    <li><a href="%s">%s</a></li>' % (h, esc(t)) for _i, h, t, _x in files
    )
    nav = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN">
<head><meta charset="utf-8"/><title>目录</title></head>
<body>
<nav epub:type="toc" id="toc">
  <h1>目录</h1>
  <ol>
%s
  </ol>
</nav>
</body>
</html>
""" % nav_items

    manifest_items = [
        '    <item id="%s" href="%s" media-type="application/xhtml+xml"/>' % (i, h) for i, h, _t, _x in files
    ]
    for idx, (href, (_resolved, mime)) in enumerate(image_map.items(), start=1):
        manifest_items.append('    <item id="img-%02d" href="%s" media-type="%s"/>' % (idx, esc(href), mime))
    manifest = "\n".join(manifest_items)
    spine = "\n".join('    <itemref idref="%s"/>' % i for i, _h, _t, _x in files)
    uid = "logs-" + re.sub(r"[^a-z0-9]+", "-", title.lower())[:36].strip("-")
    opf = """<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="uid">urn:uuid:%s</dc:identifier>
    <dc:title>%s</dc:title>
    <dc:creator>%s</dc:creator>
    <dc:language>%s</dc:language>
    <meta property="dcterms:modified">2026-09-25T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="css" href="style.css" media-type="text/css"/>
%s
  </manifest>
  <spine>
%s
  </spine>
</package>
""" % (uid, esc(title), esc(author or "未署名"), esc(meta.get("language", "zh-CN")), manifest, spine)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", CONTAINER_XML)
        zf.writestr("OEBPS/content.opf", opf)
        zf.writestr("OEBPS/nav.xhtml", nav)
        zf.writestr("OEBPS/style.css", build_css(style, extra_css))
        for _i, href, _t, xhtml in files:
            zf.writestr("OEBPS/%s" % href, xhtml)
        for href, (resolved, _mime) in image_map.items():
            with open(resolved, "rb") as img_f:
                zf.writestr("OEBPS/%s" % href, img_f.read())
    return len(files), total


def cjk_count(lines):
    return len(re.findall(r"[\u4e00-\u9fff]", "\n".join(lines)))


def print_presets():
    print("可用主题预设（对白 vs 描述 —— 字号 ｜ 颜色）：")
    labels = {"reader": "默认：阅读", "print": "高对比：打印", "mono": "灰度：墨水屏"}
    for name in ("reader", "print", "mono"):
        p = PRESETS[name]
        print("  {name:<6} 对白 {ds} {dc} ｜ 描述 {as_} {ac}   （{desc}）".format(
            name=name,
            ds=DEFAULT_STYLE["dialogue_size"],
            dc=p["dialogue_color"],
            as_=DEFAULT_STYLE["action_size"],
            ac=p["action_color"],
            desc=labels[name],
        ))
    print("此外可逐项覆盖：--dialogue-size/--action-size/--dialogue-color/--action-color/…")


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="md_to_epub.py",
        description="剧集正文 → EPUB 3 电子书（对白与描述按字号+颜色区分，含格式选项）",
    )
    parser.add_argument("files", nargs="*", help="集正文 .md（可多个）；或配合 --dir 使用")
    parser.add_argument("--dir", help="目录模式：自动取该目录下所有集文件（排除 00-/01-/99- 前缀），并用 01-*.md 生成前置页")
    parser.add_argument("-o", "--out", help="输出 .epub 路径（缺省输出到 scripts/output/ 目录）")
    parser.add_argument("--preset", choices=("reader", "print", "mono"), default="reader",
                        help="主题预设（默认 reader：对白默认色大字、描述小号中灰）")
    parser.add_argument("--dialogue-size", help="对白字号，如 1.08em")
    parser.add_argument("--action-size", help="描述（动作行）字号，如 0.92em")
    parser.add_argument("--dialogue-color", help="对白颜色，默认 inherit（阅读器默认色）")
    parser.add_argument("--action-color", help="描述（动作行）颜色，如 #5c5c5c")
    parser.add_argument("--character-color", help="角色名颜色，默认 inherit（阅读器默认色）")
    parser.add_argument("--paren-color", help="括号提示颜色，如 #6a6a6a")
    parser.add_argument("--scene-color", help="场标颜色，如 #333333")
    parser.add_argument("--line-height", help="行距，如 1.6")
    parser.add_argument("--css", help="追加自定义 CSS 文件（最后应用，优先级最高）")
    parser.add_argument("--title", help="覆盖书名")
    parser.add_argument("--author", help="覆盖作者")
    parser.add_argument("--lang", help="覆盖语言，如 zh-CN")
    parser.add_argument("--list-presets", action="store_true", help="查看全部预设及其字号/颜色")
    return parser


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.list_presets:
        print_presets()
        sys.exit(0)

    if not args.files and not args.dir:
        parser.print_help()
        sys.exit(1)

    if args.dir:
        d = args.dir
        all_md = sorted(glob.glob(os.path.join(d, "*.md")))
        ep_like = [p for p in all_md if re.match(r"^第\d+集", os.path.basename(p))]
        # 目录模式只把「第X集-*.md」当集正文；自检报告等杂项 md 不进 EPUB。
        # 无此类命名时保留旧行为，兼容其他项目。
        srcs = ep_like or [
            p for p in all_md
            if not os.path.basename(p).startswith(("00-", "01-", "99-"))
        ]
        front_srcs = sorted(glob.glob(os.path.join(d, "01-*.md")))
        back_srcs = sorted(glob.glob(os.path.join(d, "99-*.md")))
    else:
        srcs = [a for a in args.files if a.endswith(".md")]
        front_srcs = []
        back_srcs = []
    if not srcs:
        print("错误：没有找到输入文件")
        sys.exit(1)

    style = resolve_style(args)

    extra_css = ""
    if args.css:
        if not os.path.exists(args.css):
            print("错误：自定义 CSS 不存在 %s" % args.css)
            sys.exit(1)
        extra_css = open(args.css, encoding="utf-8").read()

    meta, eps_bodies, fronts, backs = {}, [], [], []
    for p in front_srcs:
        if not os.path.exists(p):
            continue
        text = open(p, encoding="utf-8").read()
        if not meta:
            m, _ = parse_frontmatter(text)
            meta = m
        fronts.extend(split_front(text))
    for p in srcs:
        if not os.path.exists(p):
            print("错误：文件不存在 %s" % p)
            sys.exit(1)
        text = open(p, encoding="utf-8").read()
        m, _ = parse_frontmatter(text)
        if not meta:
            meta = m
        found = split_episodes(text)
        if not found:
            print("警告：%s 里没有找到 `第X集《…》` 标题" % os.path.basename(p))
        eps_bodies.extend(found)

    for p in back_srcs:
        if os.path.exists(p):
            backs.extend(split_front(open(p, encoding="utf-8").read()))

    if not eps_bodies:
        print("错误：未找到集标记 `第X集《…》`")
        sys.exit(1)

    if args.title:
        meta["title"] = args.title
    if args.author:
        meta["author"] = args.author
    if args.lang:
        meta["language"] = args.lang

    out = args.out
    if not out:
        os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)
        out = os.path.join(DEFAULT_OUTPUT_DIR,
                           os.path.splitext(os.path.basename(srcs[0]))[0].split("-")[0] + "-全季.epub")

    base_dir = args.dir if args.dir else os.path.dirname(os.path.abspath(srcs[0]))
    n, total = build(meta, eps_bodies, out, fronts, style, extra_css, base_dir=base_dir, backs=backs)
    print("✅ EPUB 导出完成：%s" % out)
    print("  章节数：%d（封面 + %d 前置页 + %d 集 + %d 附录）" % (n, len(fronts), len(eps_bodies), len(backs)))
    print("  场数：%d｜台词条数：%d｜动作行：%d" % (total["scenes"], total["dialogue"], total["action"]))
    print("  🎨 格式：preset={p} ｜ 对白 {ds} {dc} ｜ 描述 {as_} {ac}".format(
        p=args.preset,
        ds=style["dialogue_size"], dc=style["dialogue_color"],
        as_=style["action_size"], ac=style["action_color"],
    ))
    if extra_css:
        print("  已追加自定义 CSS：%s" % args.css)
    for num, ep_title, body in eps_bodies:
        print("  第%s集《%s》 汉字 %d" % (num, ep_title, cjk_count(body)))
    print("  全季汉字合计：%d" % sum(cjk_count(b) for _n, _t, b in eps_bodies))
    sys.exit(0)


if __name__ == "__main__":
    main()
