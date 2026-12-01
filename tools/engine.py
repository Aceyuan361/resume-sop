# -*- coding: utf-8 -*-
"""简历主题引擎 v4：内容数据 × 主题配方 = 单文件 HTML（内嵌字体与照片，可打印成 PDF）。

v4 相对 v3 的改法（依据参照墙调研与真实用户反馈）：
- 纸面一律浅色；证件照永远是彩色，永远是头部的视觉中心。不做黑白照片，不做黑底白字。
- 主题 = 配色方案 × 构图（8 种，名字与照片的关系各不相同）× 装饰语言 × 组件样式 × 字体。
- 主题色只出现在固定位置：名字的色块、栏目标题、小标题、日期、图表。
- 下载件（图标）只存几何数据，这里生成 <svg> 时逐个属性转义。
"""
import base64
import html
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
ASSETS = os.path.join(ROOT, "assets")
ICONS = json.load(io.open(os.path.join(ASSETS, "icons.json"), encoding="utf-8"))

LATIN = {
    None: None,
    "outfit": ("Outfit", "outfit", [500, 800]),
    "nunito": ("Nunito", "nunito", [600, 800]),
    "playfair": ("Playfair Display", "playfair-display", [600, 800]),
    "jb": ("JetBrains Mono", "jetbrains-mono", [400, 700]),
    "space": ("Space Mono", "space-mono", [400, 700]),
    "dm": ("DM Mono", "dm-mono", [400, 500]),
}

# 配色方案：paper 纸面 / ink 正文 / pri 主题色 / pri_ink 主题色上的字 / acc 强调色 / acc_ink 强调色上的字
SCHEMES = {
    "abyss":      dict(paper="#F4F7FC", ink="#131F36", pri="#1D4ED8", pri_ink="#FFFFFF", acc="#0E7C8A", acc_ink="#FFFFFF"),
    "sky":        dict(paper="#F3F8FE", ink="#14243A", pri="#2570CE", pri_ink="#FFFFFF", acc="#F28A00", acc_ink="#3A2000"),
    "lagoon":     dict(paper="#F0FAF9", ink="#0F2E2C", pri="#0D7F81", pri_ink="#FFFFFF", acc="#E89B06", acc_ink="#3B2800"),
    "aurora":     dict(paper="#F3FBF5", ink="#163024", pri="#0C8259", pri_ink="#FFFFFF", acc="#2456D6", acc_ink="#FFFFFF"),
    "sage":       dict(paper="#FAFBF8", ink="#2A332C", pri="#4F7D54", pri_ink="#FFFFFF", acc="#E07A4A", acc_ink="#3D1C0A"),
    "mist":       dict(paper="#F7FAFD", ink="#243447", pri="#3F6E9E", pri_ink="#FFFFFF", acc="#E9952F", acc_ink="#3A2400"),
    "apricot":    dict(paper="#FFF9F4", ink="#3A2E28", pri="#BE5230", pri_ink="#FFFFFF", acc="#237F6D", acc_ink="#FFFFFF"),
    "navy":       dict(paper="#FBFAF6", ink="#1B2333", pri="#1E3A5F", pri_ink="#FFFFFF", acc="#C0921C", acc_ink="#2E2405"),
    "forest":     dict(paper="#F7FAF7", ink="#1C2A22", pri="#1F5138", pri_ink="#FFFFFF", acc="#C0921C", acc_ink="#2E2405"),
    "wine":       dict(paper="#FBF7F7", ink="#2A1B20", pri="#7A1F35", pri_ink="#FFFFFF", acc="#B8860B", acc_ink="#2E2203"),
    "oxblood":    dict(paper="#FAF6F6", ink="#2A1B1E", pri="#6D1A2D", pri_ink="#FFFFFF", acc="#4E5A68", acc_ink="#FFFFFF"),
    "vermilion":  dict(paper="#F6F0E1", ink="#2B2620", pri="#B5382A", pri_ink="#FFFFFF", acc="#2F5D62", acc_ink="#FFFFFF"),
    "dai":        dict(paper="#F4EFE4", ink="#232A2D", pri="#34586A", pri_ink="#FFFFFF", acc="#B5382A", acc_ink="#FFFFFF"),
    "bamboo":     dict(paper="#F5F4EA", ink="#28302A", pri="#5F7D4F", pri_ink="#FFFFFF", acc="#B5382A", acc_ink="#FFFFFF"),
    "peach":      dict(paper="#FFF4F0", ink="#3D2724", pri="#FF7E6B", pri_ink="#4A1A14", acc="#FFC53D", acc_ink="#3A2A00"),
    "lemon":      dict(paper="#FFFBEC", ink="#33301F", pri="#0E8275", pri_ink="#FFFFFF", acc="#FFC53D", acc_ink="#3A2A00"),
    "mint":       dict(paper="#F0FBF6", ink="#1F3330", pri="#0B816B", pri_ink="#FFFFFF", acc="#F26B4A", acc_ink="#3D1408"),
    "rose":       dict(paper="#FDF5F5", ink="#332229", pri="#B94E67", pri_ink="#FFFFFF", acc="#C9922E", acc_ink="#2E2205"),
    "coral":      dict(paper="#FFF6F2", ink="#3A2522", pri="#C93E34", pri_ink="#FFFFFF", acc="#177F73", acc_ink="#FFFFFF"),
    "mauve":      dict(paper="#FAF3F3", ink="#33262B", pri="#9C4A5E", pri_ink="#FFFFFF", acc="#C98A5B", acc_ink="#3A230F"),
    "tangerine":  dict(paper="#FFF8F1", ink="#2E221B", pri="#C93E12", pri_ink="#FFFFFF", acc="#0B7A82", acc_ink="#FFFFFF"),
    "lime":       dict(paper="#F6FBF3", ink="#1F2D2A", pri="#1C7C74", pri_ink="#FFFFFF", acc="#B5C400", acc_ink="#232B00"),
    "sunflower":  dict(paper="#FFFCF2", ink="#33301B", pri="#E39C00", pri_ink="#3A2800", acc="#2A7A62", acc_ink="#FFFFFF"),
    "med":        dict(paper="#F1FBFB", ink="#123336", pri="#0B7F8F", pri_ink="#FFFFFF", acc="#F26B4A", acc_ink="#3D1408"),
    "amber":      dict(paper="#FFFBF0", ink="#33291A", pri="#EE9D12", pri_ink="#3A2800", acc="#2A7899", acc_ink="#FFFFFF"),
    "ivory":      dict(paper="#FCFAF2", ink="#2A2620", pri="#7A5C2E", pri_ink="#FFFFFF", acc="#3F5B73", acc_ink="#FFFFFF"),
    # v4.3 补缺口：公文 / 中性 / 工业 / 工程 / 医疗第二套 / 杂志
    "gongwen":    dict(paper="#FBF9F4", ink="#1F1B18", pri="#A6192E", pri_ink="#FFFFFF", acc="#1D4E89", acc_ink="#FFFFFF"),
    "graphite":   dict(paper="#FCFCFB", ink="#1A1C1F", pri="#3A4450", pri_ink="#FFFFFF", acc="#B04A2F", acc_ink="#FFFFFF"),
    "industrial": dict(paper="#F4F5F6", ink="#1C1E21", pri="#2F3337", pri_ink="#FFFFFF", acc="#E8590C", acc_ink="#1C1E21"),
    "blueprint":  dict(paper="#F2F6FB", ink="#15243A", pri="#1B4F8A", pri_ink="#FFFFFF", acc="#D99000", acc_ink="#1F1600"),
    "clinic":     dict(paper="#F6FAFA", ink="#1C3236", pri="#0F766E", pri_ink="#FFFFFF", acc="#F2994A", acc_ink="#3D2400"),
    "editorial":  dict(paper="#FAFAF7", ink="#141414", pri="#141414", pri_ink="#FFFFFF", acc="#1F3FCF", acc_ink="#FFFFFF"),
}

CARDS = {  # 底色 / 边框 / 阴影 / 卡内标签底
    "tint":    ("var(--pri-soft)", "none", "none", "#ffffff"),
    "white":   ("#ffffff", ".25mm solid var(--line)", "none", "var(--pri-soft)"),
    "outline": ("transparent", ".3mm solid var(--pri-mid)", "none", "#ffffff"),
    "shadow":  ("#ffffff", "none", "0 1.2mm 4.4mm PRI18", "var(--pri-soft)"),
    "sticker": ("#ffffff", ".55mm solid var(--pri)", "0 1.6mm 0 PRI16", "var(--pri-soft)"),
}
CHIPS = {  # 底色 / 边框 / 圆角
    "pill":    ("var(--pri-soft)", "none", "999px"),
    "outline": ("#ffffff", ".25mm solid var(--line)", "999px"),
    "sticker": ("#ffffff", ".42mm solid var(--pri)", "999px"),
    "tag":     ("var(--pri)", "none", "1.2mm"),
}
RADII = {"sharp": "1.4mm", "soft": "3mm", "round": "6mm"}
HEADERS = ("tile", "bar", "underline", "pill", "num", "center", "brush", "tag", "plain")
LAYOUTS = ("banner", "side", "card", "center", "block", "time", "vert", "stick", "align", "edit")
DECORS = ("mesh", "grid", "dots", "blob", "burst", "soft", "wave", "flat", "clean", "paper", "redrule", "stripe", "marks")
DEFAULT_ICONS = {"profile": "id-card", "projects": "rocket", "jobs": "briefcase", "skills": "layers",
                 "edu": "graduation-cap", "career": "route", "open": "git-branch", "extras": "music"}


# ---------- 颜色 ----------
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """t 是 a 所占比例。"""
    return "#%02X%02X%02X" % tuple(int(round(x * t + y * (1 - t))) for x, y in zip(rgb(a), rgb(b)))


def rgba(h, a):
    return "rgba(%d,%d,%d,%.2f)" % (rgb(h) + (a,))


def lum(h):
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (v / 255 for v in rgb(h))
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def resolve(t):
    """把主题配方补全成可直接取用的变量表。"""
    th = dict(t)
    s = SCHEMES[t["scheme"]]
    paper, ink, pri, pink = s["paper"], s["ink"], s["pri"], s["pri_ink"]
    acc, aink = s["acc"], s["acc_ink"]
    assert lum(paper) > 0.6, "纸面必须是浅色：" + t["key"]
    v = {
        "paper": paper, "ink": ink, "muted": mix(ink, paper, .62), "line": mix(ink, paper, .16),
        "gridc": mix(pri, paper, .11),
        "pri": pri, "pri-ink": pink, "pri-soft": mix(pri, paper, .12), "pri-mid": mix(pri, paper, .32),
        "pri-deep": mix(pri, "#000000", .76), "pri-light": mix(pri, "#ffffff", .66),
        "acc": acc, "acc-ink": aink, "acc-soft": mix(acc, paper, .2),
        "side-line": rgba(pink, .3), "side-muted": rgba(pink, .8), "side-panel": rgba(pink, .11),
        "side-acc": acc if contrast(acc, pri) >= 3 else pink,
    }
    cb, bd, sh, pill = CARDS[t.get("card", "tint")]
    v["card-bg"], v["card-bd"], v["pill"] = cb, bd, pill
    v["card-sh"] = sh.replace("PRI18", rgba(pri, .18)).replace("PRI16", rgba(pri, .16))
    v["chip-bg"], v["chip-bd"], v["r-chip"] = CHIPS[t.get("chip", "pill")]
    v["chip-ink"] = "var(--pri-ink)" if t.get("chip") == "tag" else "var(--ink)"
    v["r-card"] = "6mm" if t.get("card") == "sticker" else RADII[t.get("radius", "soft")]
    th["_v"] = v
    th["_contrast"] = (contrast(pink, pri), contrast(aink, acc))
    th["decor_cls"] = " ".join("d-" + d for d in t.get("decor", ())) + " b-" + t.get("bullet", "dot")
    return th


# ---------- 小工具 ----------
def E(s):
    return html.escape(str(s), quote=False)


def md(s):
    """只认一种标记：**加粗**（留给原文里的数字）。"""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(s))


def fmt(t, *a):
    assert t.count("%s") == len(a), "占位符 %d 个，实参 %d 个：%s" % (t.count("%s"), len(a), t[:50])
    return t % a


def _shapes(items):
    out = []
    for tag, a in items:
        attrs = " ".join('%s="%s"' % (k, html.escape(str(v), quote=True)) for k, v in a.items())
        out.append("<%s %s/>" % (tag, attrs))
    return "".join(out)


def icon(name, sw=1.7):
    b = ICONS["brand"].get(name)
    if b:
        return ('<svg class="ic" viewBox="0 0 24 24" style="fill:%s" aria-hidden="true">%s</svg>'
                % (b["hex"], _shapes(b["shapes"])))
    u = ICONS["ui"].get(name)
    if u:
        return ('<svg class="ic ic-line" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
                % (sw, _shapes(u["shapes"])))
    return ""


def _face(family, fn, weight):
    with open(os.path.join(ASSETS, "fonts", fn), "rb") as fh:
        data = base64.b64encode(fh.read()).decode("ascii")
    return ("@font-face{font-family:'%s';font-style:normal;font-weight:%d;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}" % (family, weight, data))


def fonts_css(th):
    spec = LATIN[th.get("latin")]
    if not spec:
        return ""
    fam, slug, ws = spec
    return "".join(_face(fam, "%s-%d.woff2" % (slug, w), w) for w in ws)


def photo_uri(c):
    """照片内嵌成 data URI，成品单文件不依赖外部图片。相对路径先按简历数据文件所在目录找，再按 skill 根目录找。"""
    rel = c.get("photo") or ""
    if not rel:
        return ""
    cands = [rel] if os.path.isabs(rel) else [os.path.join(c.get("_dir") or ROOT, rel), os.path.join(ROOT, rel)]
    for f in cands:
        if os.path.isfile(f):
            with open(f, "rb") as fh:
                head, data = fh.read(12), fh.read()
            kind = "jpeg" if head[:2] == b"\xff\xd8" else "webp" if head[:4] == b"RIFF" else "png"
            return "data:image/%s;base64,%s" % (kind, base64.b64encode(head + data).decode("ascii"))
    return ""


def load_content(path=None):
    """读入简历内容：不给路径用内置的演示人物；给了路径就加载那个 .py 文件（里面要有一个 C）。"""
    if not path:
        from content_demo import C
        c = dict(C)
        c["_dir"] = ROOT
        return c
    import importlib.util
    real = os.path.realpath(path)
    if not os.path.isfile(real):
        raise SystemExit("找不到简历数据文件：%s" % path)
    spec = importlib.util.spec_from_file_location("resume_content", real)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    c = dict(mod.C)
    c["_dir"] = os.path.dirname(real)
    return c


def name_size(c, cap, room):
    return "min(%smm, %.1fmm)" % (cap, room / max(1, len(c["name"])))


# ---------- 组件 ----------
def sec(title, key, th, node=False):
    st = th.get("head", "tile")
    name = th.get("icons", {}).get(key) or DEFAULT_ICONS.get(key, "sparkles")
    lead = "" if st in ("bar", "plain") else '<span class="sec-ic">%s</span>' % icon(name)
    return fmt('<h2 class="sec h-%s%s">%s<span class="sec-t">%s</span><span class="sec-rule"></span></h2>',
               st, " node" if node else "", lead, E(title))


def glyph(name):
    """品牌图标一律垫白底小块：黑标落在深色底上会消失。"""
    if name in ICONS["brand"]:
        return '<span class="gtile">%s</span>' % icon(name)
    return icon(name)


def chip(it):
    if isinstance(it, (tuple, list)):
        label, slug = it
        ic = icon(slug) if slug else ""
        return '<span class="chip">%s%s</span>' % ('<span class="ctile">%s</span>' % ic if ic else "", E(label))
    return '<span class="chip">%s</span>' % E(it)


def _sec_title(c, key, default):
    """允许求职者自定义章节标题（如把项目改为「核心业绩」「校园经历」），未填则用通用默认词。"""
    custom = c.get("section_titles", {})
    return c.get(key + "_title") or custom.get(key) or default


def _sec_block(c, key, default, th, inner, node=False):
    """有内容才输出节标题与正文，避免空模块留孤零零的标题。"""
    if not inner:
        return ""
    return sec(_sec_title(c, key, default), key, th, node) + inner


def _box_row(items, default_cls="duo"):
    """只把非空块包进 .box；全部为空则不输出，避免出现空边框格子。"""
    alive = [x for x in items if x]
    if not alive:
        return ""
    cls = {1: "solo", 2: "duo", 3: "trio"}.get(len(alive), default_cls)
    return '<div class="%s">%s</div>' % (cls, "".join('<div class="box">%s</div>' % x for x in alive))


def chips(items):
    if not items:
        return ""
    return '<div class="chips">%s</div>' % "".join(chip(i) for i in items)


def skills_html(c):
    sk = c.get("skills") or []
    if not sk:
        return ""
    out = []
    for item in sk:
        if isinstance(item, (tuple, list)) and len(item) == 3:
            name, ic, items = item
        elif isinstance(item, (tuple, list)) and len(item) == 2:
            name, items = item
            ic = ""
        else:
            continue
        out.append('<div class="grp"><div class="grp-h">%s%s</div>%s</div>' % (
            icon(ic) if ic else "", E(name), chips(items)))
    return "".join(out)


def edu_html(c):
    eds = c.get("education") or []
    if not eds:
        return ""
    return '<div class="edu">%s</div>' % "".join(
        '<div class="edu-i"><div class="edu-s">%s</div><div class="edu-d">%s</div>'
        '<div class="edu-y">%s</div></div>' % (E(s), E(d), E(y)) for s, d, y in eds)


def contact_html(c):
    return "".join('<li>%s<span>%s</span></li>' % (glyph(ic), E(txt)) for ic, txt in (c.get("contact") or []))


def cline_html(c):
    return "".join('<span>%s%s</span>' % (glyph(ic), E(txt)) for ic, txt in (c.get("contact") or []))


def facts_html(c):
    return "".join('<li class="fact"><b>%s</b><span>%s</span></li>' % (E(a), E(b or "")) for a, b in (c.get("facts") or []))


def facts_inline(c):
    """概况排成一行，中间用间隔点分开：数字类的写"值+说明"，文字类的写"说明+值"。"""
    fs = c.get("facts") or []
    if not fs:
        return ""
    out = []
    for a, b in fs:
        num = re.match(r"^[\d.]+(?:[–\-~]\d+)?[A-Za-z%]*$", str(a)) is not None
        out.append('<span>%s</span>' % (('<b>%s</b>%s' % (E(a), E(b or ""))) if num else
                                       ('%s<b>%s</b>' % (E(b or ""), E(a)))))
    return '<p class="a-facts">%s</p>' % "".join(out)


def photo_html(c, th, extra=""):
    """证件照永远彩色：形状、描边、错位色块由主题决定，没有任何滤镜。"""
    uri = photo_uri(c)
    if not uri:
        return ""
    return '<div class="photo %s %s%s"><img src="%s" alt="%s"></div>' % (
        th.get("photo", "ph-circle"), th.get("ring", ""), (" " + extra) if extra else "", uri, E(c["name"]))


def lead_html(c, box=False):
    ld = c.get("lead") or []
    if not ld:
        return ""
    if isinstance(ld, str):
        ld = [ld]
    inner = "".join("<p>%s</p>" % md(x) for x in ld if x)
    if not inner:
        return ""
    return '<div class="box leadbox">%s</div>' % inner if box else '<div class="lead">%s</div>' % inner


def open_html(c):
    """可选模块：开源项目 / 个人作品集 / 获奖证书；非技术用户留空则优雅隐藏。"""
    o = c.get("open")
    if not o or not o.get("name"):
        return ""
    url_s = E(o.get("url", "")).replace("/", "/<wbr>") if o.get("url") else ""
    url_html = '<div class="open-u">%s</div>' % url_s if url_s else ""
    return fmt('<div class="open"><div class="open-h"><div class="open-ic">%s</div><div class="open-t">%s</div></div>'
               '<p class="open-d">%s</p>%s</div>',
               icon(o.get("icon", "git-branch")), E(o["name"]), md(o.get("text", "")), url_html)


def honest_html(c, pin=False):
    h = c.get("honest", "")
    if not h:
        return ""
    return '<p class="%s">%s</p>' % ("pin honest" if pin else "honest", md(h))


def slim(c, th, paper=False):
    return fmt('<header class="hd slim%s"><span class="name-s">%s</span><span class="title-s">%s</span>'
               '<span class="pg">2 / 2</span></header>',
               " paper" if paper else "", E(c["name"]), E(_sec_title(c, "jobs", "工作经历")))


def lanes_svg(inp, core, outs, th):
    """项目流程图示：一个输入 → 核心 → 并行的几个输出。横向铺满，高度随输出数量变化。"""
    rx = 3.0 if th.get("radius", "soft") != "sharp" else 1.0
    n = len(outs)
    oh, og = 18, 5
    total = n * oh + (n - 1) * og
    H = max(50, total + 8)
    cy = H / 2.0
    xi, wi, xc, wc, hc = 0, 104, 140, 150, 36
    xo, wo, bus = 346, 114, 318
    ln = 'stroke="var(--muted)" stroke-width="1" fill="none"'
    tx = '<text x="%g" y="%g" text-anchor="middle" dominant-baseline="central" font-size="%s"%s style="fill:%s">%s</text>'
    s = ['<svg class="dg" viewBox="0 0 460 %d" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' % H]
    s.append('<rect x="%g" y="%g" width="%g" height="24" rx="%g" style="fill:var(--pill);stroke:var(--line)"/>' % (xi, cy - 12, wi, rx))
    s.append(tx % (xi + wi / 2, cy, "11", "", "var(--ink)", E(inp)))
    s.append('<path d="M%g %gH%g" %s/>' % (xi + wi, cy, xc, ln))
    s.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" style="fill:var(--acc)"/>' % (xc, cy - hc / 2, wc, hc, rx))
    s.append(tx % (xc + wc / 2, cy, "11.5", ' font-weight="700"', "var(--acc-ink)", E(core)))
    ys = [cy - total / 2.0 + oh / 2.0 + i * (oh + og) for i in range(n)]
    s.append('<path d="M%g %gH%g" %s/>' % (xc + wc, cy, bus, ln))
    s.append('<path d="M%g %gV%g" %s/>' % (bus, ys[0], ys[-1], ln))
    for y, o in zip(ys, outs):
        s.append('<path d="M%g %gH%g" %s/>' % (bus, y, xo - 3, ln))
        s.append('<path d="M%g %gL%g %gL%g %g" %s/>' % (xo - 8, y - 3, xo - 4, y, xo - 8, y + 3, ln))
        s.append('<circle cx="%g" cy="%g" r="2.2" style="fill:var(--muted)"/>' % (bus, y))
        s.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" style="fill:var(--pill);stroke:var(--line)"/>' % (xo, y - oh / 2.0, wo, oh, rx))
        s.append(tx % (xo + wo / 2, y, "10.5", "", "var(--ink)", E(o)))
    s.append("</svg>")
    return "".join(s)


def flowline(inp, core, outs):
    """紧凑版流程：一行标签，输入 → 核心（强调色）→ 输出。"""
    arrow = '<span class="fl-a">%s</span>' % icon("arrow-right", 2)
    return fmt('<div class="flowline"><span class="fl-in">%s</span>%s<span class="fl-core">%s</span>%s%s</div>',
               E(inp), arrow, E(core), arrow,
               "".join('<span class="fl-out">%s</span>' % E(o) for o in outs))


def project_card(p, th, compact):
    flow = p.get("flow")
    if flow and len(flow) == 3 and flow[2]:
        inp, core, outs = flow
        visual = flowline(inp, core, outs) if compact else lanes_svg(inp, core, outs, th)
    else:
        visual = ""
    kind_html = '<div class="card-k">%s</div>' % E(p["kind"]) if p.get("kind") else ""
    status_html = '<span class="stamp">%s</span>' % E(p["status"]) if p.get("status") else ""
    return fmt('<article class="card%s"><div class="card-h"><div class="card-t">%s</div>%s%s</div>%s<ul class="pts">%s</ul></article>',
               " narrow" if compact else "", E(p["name"]), kind_html, status_html, visual,
               "".join("<li>%s</li>" % md(x) for x in (p.get("points") or [])))


def projects(th, mode):
    """grid = 2×2 紧凑卡；stack = 通栏大流程图卡；rows = 时间轴行（无卡片外框）。"""
    ps = th["_c"].get("projects") or []
    if not ps:
        return ""
    body = "".join(project_card(p, th, mode != "stack") for p in ps)
    return {"grid": '<div class="grid2">%s</div>', "stack": '<div class="stack">%s</div>',
            "rows": '<div class="rows">%s</div>'}[mode] % body


def figs_html(f):
    if not f or not f.get("rows"):
        return ""
    m = f.get("max") or 100
    rows = "".join('<div class="fig"><div class="fig-l">%s</div><div class="fig-tr">'
                   '<div class="fig-f" style="width:%d%%"></div></div><div class="fig-v">%s</div></div>'
                   % (E(l), min(100, round(v / float(m) * 100)), E(val)) for l, v, val in f["rows"])
    return '<div class="figs"><div class="figs-t">%s</div>%s</div>' % (E(f.get("title", "关键成果")), rows)


def _job(j, c, fig=False, mini=False):
    intro = '<p class="job-i">%s</p>' % md(j["intro"]) if j.get("intro") and not mini else ""
    f_html = figs_html(c.get("figs")) if (fig and j.get("figs") and c.get("figs")) else ""
    return fmt('<div class="job%s"><div class="job-h"><div class="job-n"><span class="job-c">%s</span>'
               '<span class="job-r">%s</span></div><span class="job-y">%s</span></div>%s<ul class="pts">%s</ul>%s</div>',
               " mini" if mini else "", E(j["company"]), E(j.get("role", "")), E(j.get("period", "")), intro,
               "".join("<li>%s</li>" % md(x) for x in (j.get("points") or [])), f_html)


def jobs_html(c, figs=True, tail=False):
    """tail=True 时，条形图与后几段经历并排，省出竖向空间；无条形图或经历少时优雅降级。"""
    js = c.get("jobs") or []
    if not js:
        return ""
    has_figs = bool(figs and c.get("figs") and c["figs"].get("rows"))
    if tail and has_figs and len(js) > 1:
        out = [_job(js[0], c, False)]
        out.append('<div class="jtail"><div>%s</div><div>%s</div></div>' % (
            figs_html(c["figs"]), "".join(_job(j, c, mini=True) for j in js[1:])))
        return "".join(out)
    out = [_job(js[0], c, has_figs)]
    out += [_job(j, c) for j in js[1:]]
    return "".join(out)


def career_svg(l, mini=False):
    """职业路径：按年份铺开的几条并行阶段，最新一条用强调色。mini 版给窄栏用；留空则隐藏。"""
    if not l or not l.get("rows"):
        return ""
    rows = l["rows"]
    n = len(rows)
    y0, y1 = l["from"], l["to"] + 1
    if mini:
        top, rh, W, x0, x1, f_lab, f_year, step = 18, 21, 190, 92, 190, 10, 8.5, 3
    else:
        top, rh, W, x0, x1, f_lab, f_year, step = 20, 17, 520, 118, 514, 10.5, 9.5, 1
    H = top + n * rh + 14
    X = lambda v: x0 + (v - y0) / float(max(1, y1 - y0)) * (x1 - x0)
    s = ['<svg class="dg lanes%s" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' % (" mini" if mini else "", W, H)]
    for y in range(l["from"], l["to"] + 1, step):
        s.append('<path d="M%g 8V%g" stroke="var(--line)" stroke-width="1" fill="none"/>' % (X(y), H - 12))
        s.append('<text x="%g" y="8" text-anchor="middle" dominant-baseline="central" font-size="%s" style="fill:var(--muted)">%d</text>' % (X(y if mini else y + .5), f_year, y))
    s.append('<path d="M%g 8V%g" stroke="var(--line)" stroke-width="1" fill="none"/>' % (X(y1), H - 12))
    for i, (lab, a, b) in enumerate(rows):
        cy = top + i * rh + rh / 2.0
        last = i == n - 1
        op = 1.0 if last else .4 + .45 * i / max(1, n - 2)
        name = lab.split(" · ")[0] if mini else lab
        s.append('<text x="0" y="%g" dominant-baseline="central" font-size="%s" font-weight="600" style="fill:var(--ink)">%s</text>' % (cy, f_lab, E(name)))
        s.append('<rect x="%g" y="%g" width="%g" height="9" rx="4.5" opacity="%g" style="fill:var(--%s)"/>' % (X(a), cy - 4.5, max(X(b) - X(a), 8), op, "acc" if last else "pri"))
    nx = X(l.get("now", y1))
    s.append('<path d="M%g 8V%g" stroke="var(--acc)" stroke-width="1" stroke-dasharray="2 3" fill="none"/>' % (nx, H - 12))
    if not mini:
        s.append('<text x="%g" y="%g" text-anchor="end" dominant-baseline="central" font-size="9" font-weight="700" style="fill:var(--acc)">%s</text>' % (nx - 3, H - 3, "今"))
    s.append("</svg>")
    return "".join(s)


WAVETAIL = ('<svg class="wavetail" viewBox="0 0 400 22" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M0 0H400V5C356 21 318 3 276 9C232 16 196 23 150 13C104 3 62 3 0 15Z" fill="var(--pri)"/></svg>')
WAVELINE = ('<svg class="waveline" viewBox="0 0 400 12" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M0 6C33 0 66 12 100 6C133 0 166 12 200 6C233 0 266 12 300 6C333 0 366 12 400 6" '
            'fill="none" stroke="var(--acc)" stroke-width="2.4" stroke-linecap="round"/></svg>')


# ---------- 构图 ----------
def banner_pages(c, th):
    """横幅：整幅主题色横幅，名字在左、彩色照片在右并探出横幅下沿。"""
    cls, nm = "L-banner " + th["decor_cls"], name_size(c, 20, 96)
    wave = WAVETAIL if "wave" in th.get("decor", ()) else ""
    ext = (_sec_block(c, "extras", "其他", th, chips(c.get("extras", []))) + honest_html(c))
    p1_boxes = _box_row([open_html(c), _sec_block(c, "edu", "教育经历", th, edu_html(c)), ext], "trio")
    p1 = fmt('<section class="page %s" style="--name:%s"><header class="hd"><div class="hd-tx"><h1 class="name">%s</h1>'
             '<p class="title">%s</p><p class="tagline">%s</p></div>%s%s</header><ul class="crow">%s%s</ul>'
             '<main class="col body">%s%s%s</main></section>',
             cls, nm, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")), photo_html(c, th, "hang"), wave,
             contact_html(c), facts_html(c), lead_html(c),
             _sec_block(c, "projects", "项目经历", th, projects(th, "grid")), p1_boxes)
    p2 = fmt('<section class="page %s p2">%s<div class="cols"><div class="col c-a">%s%s%s</div>'
             '<div class="col c-b">%s</div></div></section>',
             cls, slim(c, th),
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             _sec_block(c, "skills", "专业技能", th, skills_html(c)), honest_html(c, True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c)))
    return (p1, p2)


def side_pages(c, th):
    """侧栏：通栏主题色侧栏放照片、大名字、简介与教育。无照片时数据移到联系方式后。"""
    cls = "L-side " + th["decor_cls"] + (" side-r" if th.get("side") == "right" else "")
    nm = name_size(c, 17, 46)
    ph = photo_html(c, th)
    fh = facts_html(c)
    idblk = ('<div class="id">%s%s</div>' % (ph, '<ul class="facts">%s</ul>' % fh if fh else "")) if ph else ""
    facts_tail = "" if ph or not fh else '<ul class="facts">%s</ul>' % fh
    p1 = fmt('<section class="page %s" style="--name:%s"><aside class="col side">%s'
             '<h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p><ul class="contact">%s</ul>%s'
             '%s%s%s%s</aside><main class="col main">%s</main></section>',
             cls, nm, idblk, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")), contact_html(c), facts_tail,
             _sec_block(c, "profile", "简介", th, lead_html(c)), open_html(c),
             _sec_block(c, "edu", "教育经历", th, edu_html(c)), honest_html(c, True),
             _sec_block(c, "projects", "项目经历", th, projects(th, "stack")))
    p2 = fmt('<section class="page %s" style="--name:%s"><aside class="col side">%s%s%s%s</aside>'
             '<main class="col main">%s</main></section>',
             cls, nm,
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             _sec_block(c, "skills", "专业技能", th, skills_html(c)),
             _sec_block(c, "extras", "其他", th, chips(c.get("extras", []))), honest_html(c, True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c)))
    return (p1, p2)


def card_pages(c, th):
    """名片：左栏一张悬浮的个人名片（大照片、名字、联系方式），右栏放项目。"""
    cls, nm = "L-card " + th["decor_cls"], name_size(c, 15, 60)
    fh = facts_html(c)
    p1 = fmt('<section class="page %s" style="--name:%s"><div class="cols c-card"><aside class="col c-a">'
             '<div class="pcard">%s<h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p>'
             '<ul class="contact">%s</ul>%s</div>%s%s%s</aside>'
             '<main class="col c-b">%s%s</main></div></section>',
             cls, nm, photo_html(c, th), E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
             contact_html(c), ('<ul class="facts">%s</ul>' % fh if fh else ""),
             _sec_block(c, "edu", "教育经历", th, edu_html(c)), open_html(c), honest_html(c, True),
             lead_html(c), _sec_block(c, "projects", "项目经历", th, projects(th, "stack")))
    p2 = fmt('<section class="page %s p2" style="--name:%s">%s<div class="cols c-card"><aside class="col c-a">%s%s%s</aside>'
             '<main class="col c-b">%s</main></div></section>',
             cls, nm, slim(c, th, paper=True),
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             _sec_block(c, "skills", "专业技能", th, skills_html(c)), honest_html(c, True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c)))
    return (p1, p2)


def center_pages(c, th):
    """居中：圆形照片与彩色大名字居中，单栏正文，适合优雅、正式的风格。"""
    cls, nm = "L-center " + th["decor_cls"], name_size(c, 16, 120)
    seal = '<p class="sealmark">%s</p>' % E(th["seal"]) if th.get("seal") else ""
    p1_boxes = _box_row([open_html(c), _sec_block(c, "edu", "教育经历", th, edu_html(c))], "duo")
    sk = skills_html(c)
    p1 = fmt('<section class="page %s p3" style="--name:%s"><header class="chead">%s%s<h1 class="name">%s</h1>'
             '<p class="title">%s</p><p class="tagline">%s</p><p class="cline">%s</p></header><div class="drule"></div>'
             '<main class="col body">%s%s%s</main></section>',
             cls, nm, photo_html(c, th), seal, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")), cline_html(c),
             lead_html(c), _sec_block(c, "projects", "项目经历", th, projects(th, "grid")), p1_boxes)
    p2 = fmt('<section class="page %s p2 p3" style="--name:%s"><header class="chead slim"><span class="name-s">%s</span>'
             '<span class="title-s">%s · %s</span></header><div class="drule"></div>'
             '<main class="col body">%s%s%s</main></section>',
             cls, nm, E(c["name"]), E(_sec_title(c, "jobs", "工作经历")), E(_sec_title(c, "skills", "专业技能")),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c, tail=True)),
             _sec_block(c, "skills", "专业技能", th, '<div class="skills-cols4">%s</div>' % sk if sk else ""),
             honest_html(c))
    return (p1, p2)


def block_pages(c, th):
    """色块名：照片在左上，名字落在主题色色块上，联系方式靠右，正文左宽右窄。"""
    cls, nm = "L-block " + th["decor_cls"], name_size(c, 15, 84)
    p1 = fmt('<section class="page %s" style="--name:%s"><header class="bhead">%s<div class="nblock">'
             '<h1 class="name">%s</h1><p class="nsub">%s</p></div><ul class="contact">%s</ul></header>'
             '<div class="cols2"><div class="col c-l">%s</div><div class="col c-r">%s%s</div></div></section>',
             cls, nm, photo_html(c, th), E(c["name"]), E(c.get("title", "")), contact_html(c),
             _sec_block(c, "projects", "项目经历", th, projects(th, "stack")),
             lead_html(c, True), _sec_block(c, "skills", "专业技能", th, skills_html(c)))
    fg = figs_html(c.get("figs"))
    p2 = fmt('<section class="page %s p2" style="--name:%s">%s<div class="cols2 wide"><div class="col c-l">%s</div>'
             '<div class="col c-r">%s%s%s%s%s</div></div></section>',
             cls, nm, slim(c, th, paper=True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c, figs=False)),
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             ('<div class="box">%s</div>' % fg if fg else ""), open_html(c),
             _sec_block(c, "edu", "教育经历", th, edu_html(c)), honest_html(c, True))
    return (p1, p2)


def time_pages(c, th):
    """时间轴：顶部短色带，正文左侧一条时间轴带节点。"""
    cls, nm = "L-time " + th["decor_cls"], name_size(c, 15, 76)
    sub = " · ".join(x for x in (c.get("title", ""), c.get("tagline", "")) if x)
    oh = open_html(c)
    sk = skills_html(c)
    ed = edu_html(c)
    p1 = fmt('<section class="page %s" style="--name:%s"><header class="tband">%s<div class="tband-tx">'
             '<h1 class="name">%s</h1><p class="title">%s</p></div><ul class="crow inband">%s%s</ul></header>'
             '<main class="col body"><div class="tl">%s%s%s</div></main></section>',
             cls, nm, photo_html(c, th), E(c["name"]), E(sub), contact_html(c), facts_html(c),
             lead_html(c), _sec_block(c, "projects", "项目经历", th, projects(th, "rows"), True),
             ('<div class="node">%s</div>' % oh if oh else ""))
    p2 = fmt('<section class="page %s p2" style="--name:%s">%s<main class="col body"><div class="tl">%s%s%s%s</div></main></section>',
             cls, nm, slim(c, th),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c, tail=True), True),
             _sec_block(c, "skills", "专业技能", th, '<div class="skills-cols4">%s</div>' % sk if sk else "", True),
             _sec_block(c, "edu", "教育经历", th, '<div class="edu-duo">%s</div>' % ed if ed else "", True),
             honest_html(c))
    return (p1, p2)


def vert_pages(c, th):
    """竖排：右侧一条竖排名字色条配印章，正文米纸，中式风格。"""
    cls = "L-vert " + th["decor_cls"]
    seal = c.get("seal") or c["name"][-1]
    strip = fmt('<aside class="vstrip"><div class="vname">%s</div><div class="vtag">%s</div>'
                '<div class="seal">%s</div></aside>', E(c["name"]), E(c.get("tagline", "")), E(seal))
    p1_boxes = _box_row([open_html(c), _sec_block(c, "edu", "教育经历", th, edu_html(c))], "duo")
    sk = skills_html(c)
    p1 = fmt('<section class="page %s"><main class="col body"><div class="idrow">%s<div><p class="title">%s</p>'
             '<p class="tagline">%s</p></div><ul class="crow inrow">%s%s</ul></div>%s%s%s</main>%s</section>',
             cls, photo_html(c, th), E(c.get("title", "")), E(c.get("tagline", "")), contact_html(c), facts_html(c),
             lead_html(c), _sec_block(c, "projects", "项目经历", th, projects(th, "grid")), p1_boxes, strip)
    p2 = fmt('<section class="page %s"><main class="col body">%s%s%s</main>%s</section>',
             cls, _sec_block(c, "jobs", "工作经历", th, jobs_html(c, tail=True)),
             _sec_block(c, "skills", "专业技能", th, '<div class="skills-cols4">%s</div>' % sk if sk else ""),
             honest_html(c), strip)
    return (p1, p2)


def stick_pages(c, th):
    """贴纸：照片做成不规则贴纸，名字写在一条斜贴的胶带上，活泼风格。"""
    cls, nm = "L-stick " + th["decor_cls"], name_size(c, 14, 76)
    sub = " · ".join(x for x in (c.get("title", ""), c.get("tagline", "")) if x)
    ld_in = " ".join(md(x) for x in (c.get("lead") or []) if x)
    ext = (_sec_block(c, "extras", "其他", th, chips(c.get("extras", []))) + honest_html(c))
    p1_boxes = _box_row([open_html(c), _sec_block(c, "edu", "教育经历", th, edu_html(c)), ext], "trio")
    p1 = fmt('<section class="page %s" style="--name:%s"><header class="shead">%s<div class="s-tx">'
             '<span class="tape">%s</span><p class="title">%s</p>%s</div></header>'
             '<ul class="crow pills">%s%s</ul>%s<main class="col body">%s%s</main></section>',
             cls, nm, photo_html(c, th), E(c["name"]), E(sub),
             ('<p class="lead-in">%s</p>' % ld_in if ld_in else ""),
             contact_html(c), facts_html(c), WAVELINE,
             _sec_block(c, "projects", "项目经历", th, projects(th, "grid")), p1_boxes)
    p2 = fmt('<section class="page %s p2 p3" style="--name:%s"><header class="shead slim"><span class="tape">%s</span>'
             '<span class="title-s">%s</span><span class="pg">2 / 2</span></header>%s<div class="cols">'
             '<div class="col c-a">%s%s</div><div class="col c-b">%s</div></div></section>',
             cls, nm, E(c["name"]), E(_sec_title(c, "jobs", "工作经历")), WAVELINE,
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             _sec_block(c, "skills", "专业技能", th, skills_html(c)),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c)))
    return (p1, p2)


def align_pages(c, th):
    """左齐抬头：安静的字排表头（照片在左、联系方式靠右、一条主题色细线），正文是通栏的条目列表，不用卡片。
    center=True 时改成居中的公文式表头（红头 + 双线），mast 是红头那一行字。"""
    cls, nm = "L-align " + th["decor_cls"] + (" a-center" if th.get("center") else ""), name_size(c, 15, 84)
    mast = '<p class="amast">%s</p>' % E(th["mast"]) if th.get("mast") else ""
    p1_boxes = _box_row([open_html(c), _sec_block(c, "edu", "教育经历", th, edu_html(c))], "duo")
    p1 = fmt('<section class="page %s p3" style="--name:%s"><header class="ahead">%s%s'
             '<div class="a-tx"><h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p>%s</div>'
             '<ul class="contact">%s</ul></header><div class="arule"></div>'
             '<main class="col body">%s%s%s</main></section>',
             cls, nm, mast, photo_html(c, th), E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
             facts_inline(c), contact_html(c), lead_html(c),
             _sec_block(c, "projects", "项目经历", th, projects(th, "rows")), p1_boxes)
    p2 = fmt('<section class="page %s p3" style="--name:%s">%s<div class="arule slim"></div>'
             '<div class="cols"><div class="col c-a">%s%s%s</div><div class="col c-b">%s</div></div></section>',
             cls, nm, slim(c, th, paper=True),
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"), True)),
             _sec_block(c, "skills", "专业技能", th, skills_html(c)), honest_html(c, True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c)))
    return (p1, p2)


def skills_plain(c):
    sk = c.get("skills") or []
    if not sk:
        return ""
    out = []
    for item in sk:
        if isinstance(item, (tuple, list)) and len(item) == 3:
            name, _ic, items = item
        elif isinstance(item, (tuple, list)) and len(item) == 2:
            name, items = item
        else:
            continue
        out.append('<div class="el-g"><div class="el-h">%s</div><p class="el-i">%s</p></div>' % (
            E(name), E(" / ".join(x if isinstance(x, str) else x[0] for x in items))))
    return '<div class="elist">%s</div>' % "".join(out)


def entries(th):
    """杂志构图的项目条目：大号编号领头，名称、流程图（可选）与要点排在右边。"""
    ps = th["_c"].get("projects") or []
    if not ps:
        return ""
    out = []
    for i, p in enumerate(ps, 1):
        flow = p.get("flow")
        fl = flowline(flow[0], flow[1], flow[2]) if (flow and len(flow) == 3 and flow[2]) else ""
        kind_s = '<span class="ent-k">%s</span>' % E(p["kind"]) if p.get("kind") else ""
        stat_s = '<span class="ent-s">%s</span>' % E(p["status"]) if p.get("status") else ""
        out.append(fmt('<article class="ent"><div class="ent-no">%s</div><div class="ent-b">'
                       '<div class="ent-h"><span class="ent-t">%s</span>%s%s</div>%s<ul class="pts">%s</ul></div></article>',
                       "%02d" % i, E(p["name"]), kind_s, stat_s, fl,
                       "".join("<li>%s</li>" % md(x) for x in (p.get("points") or []))))
    return '<div class="ents">%s</div>' % "".join(out)


def _eopen_html(c):
    o = c.get("open")
    if not o or not o.get("name"):
        return ""
    u = '<div class="eopen-u">%s</div>' % E(o["url"]) if o.get("url") else ""
    return fmt('<div class="eopen"><div class="eopen-t">%s</div><p class="eopen-d">%s</p>%s</div>',
               E(o["name"]), md(o.get("text", "")), u)


def editorial_pages(c, th):
    """杂志：超大名字当刊头，一条粗墨线，左窄右宽两栏，条目用大号编号领头，没有卡片也没有图标。"""
    cls, nm = "L-edit " + th["decor_cls"], name_size(c, 22, 120)
    eopen = _eopen_html(c)
    ex_list = c.get("extras") or []
    extras = '<p class="e-x">%s</p>' % E("、".join(ex_list)) if ex_list else ""
    p1 = fmt('<section class="page %s p3" style="--name:%s"><header class="ehead">'
             '<div class="efolio"><span>%s</span><span>%s</span></div><h1 class="name">%s</h1>'
             '<p class="ekick"><span class="ekick-t">%s</span><span class="ekick-s">%s</span></p></header>'
             '<div class="erule"></div>'
             '<div class="ecols"><aside class="col e-l">%s<ul class="contact">%s</ul>%s%s</aside>'
             '<main class="col e-r">%s%s%s%s%s</main></div></section>',
             cls, nm, "个人简历", "01 / 02", E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
             photo_html(c, th), contact_html(c),
             _sec_block(c, "skills", "专业技能", th, skills_plain(c)), extras,
             lead_html(c), facts_inline(c), _sec_block(c, "projects", "项目经历", th, entries(th)), eopen,
             _sec_block(c, "edu", "教育经历", th, edu_html(c)))
    p2_tail = ""
    if extras or honest_html(c):
        p2_tail = fmt('<div class="ecols2"><div class="col">%s</div><div class="col">%s</div></div>',
                      _sec_block(c, "extras", "其他", th, extras), honest_html(c))
    p2 = fmt('<section class="page %s p3" style="--name:%s">%s<div class="erule slim"></div>'
             '<main class="col body">%s%s%s</main></section>',
             cls, nm, slim(c, th, paper=True),
             _sec_block(c, "jobs", "工作经历", th, jobs_html(c, tail=True)),
             _sec_block(c, "career", "职业路径", th, career_svg(c.get("lanes"))), p2_tail)
    return (p1, p2)


def _one_page_sections(c, th, proj_mode="rows", node=False, include_skills=True, include_edu=True, use_entries=False):
    """单页模式正文模块拼装：支持应届（教育优先）、在职（工作优先）或自定义顺序 c['order']。"""
    order = c.get("order") or (
        ["edu", "jobs", "projects", "skills"] if c.get("audience") == "grad"
        else ["jobs", "projects", "skills", "edu"]
    )
    sk = skills_html(c) if include_skills else ""
    ed = edu_html(c) if include_edu else ""
    proj_html = entries(th) if use_entries else projects(th, proj_mode)
    blocks = {
        "jobs": _sec_block(c, "jobs", "工作经历", th, jobs_html(c, figs=False), node),
        "projects": _sec_block(c, "projects", "项目经历", th, proj_html, node),
        "skills": _sec_block(c, "skills", "专业技能", th, '<div class="skills-cols4">%s</div>' % sk if sk else "", node),
        "edu": _sec_block(c, "edu", "教育经历", th, '<div class="edu-duo">%s</div>' % ed if ed else "", node),
    }
    return "".join(blocks.get(k, "") for k in order)


def one_page(c, th):
    """单页 A4 模式（适配 32 套主题 / 10 种构图）：专为应届生与 1–5 年职场人打造的一页饱满简历。"""
    lay = th["layout"]
    if lay == "banner":
        cls, nm = "L-banner " + th["decor_cls"], name_size(c, 20, 96)
        wave = WAVETAIL if "wave" in th.get("decor", ()) else ""
        body = _one_page_sections(c, th, proj_mode="grid")
        return (fmt('<section class="page %s one-pg" style="--name:%s"><header class="hd"><div class="hd-tx"><h1 class="name">%s</h1>'
                    '<p class="title">%s</p><p class="tagline">%s</p></div>%s%s</header><ul class="crow">%s%s</ul>'
                    '<main class="col body">%s%s%s%s</main></section>',
                    cls, nm, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")), photo_html(c, th, "hang"), wave,
                    contact_html(c), facts_html(c), lead_html(c), body, open_html(c), honest_html(c)),)

    if lay == "side":
        cls = "L-side " + th["decor_cls"] + (" side-r" if th.get("side") == "right" else "")
        nm = name_size(c, 17, 46)
        ph, fh = photo_html(c, th), facts_html(c)
        idblk = ('<div class="id">%s%s</div>' % (ph, '<ul class="facts">%s</ul>' % fh if fh else "")) if ph else ""
        facts_tail = "" if ph or not fh else '<ul class="facts">%s</ul>' % fh
        main = _one_page_sections(c, th, proj_mode="rows", include_skills=False, include_edu=False)
        return (fmt('<section class="page %s one-pg" style="--name:%s"><aside class="col side">%s'
                    '<h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p><ul class="contact">%s</ul>%s'
                    '%s%s%s%s%s</aside><main class="col main">%s%s</main></section>',
                    cls, nm, idblk, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")), contact_html(c), facts_tail,
                    _sec_block(c, "edu", "教育经历", th, edu_html(c)),
                    _sec_block(c, "skills", "专业技能", th, skills_html(c)),
                    _sec_block(c, "extras", "其他", th, chips(c.get("extras", []))),
                    open_html(c), honest_html(c, True), lead_html(c), main),)

    if lay == "card":
        cls, nm = "L-card " + th["decor_cls"], name_size(c, 12, 34)
        fh = facts_html(c)
        main = _one_page_sections(c, th, proj_mode="rows", include_skills=False, include_edu=False)
        return (fmt('<section class="page %s one-pg" style="--name:%s"><div class="cols c-card"><aside class="col c-a">'
                    '<div class="pcard">%s<h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p>'
                    '<ul class="contact">%s</ul>%s</div>%s%s%s%s</aside>'
                    '<main class="col c-b">%s%s</main></div></section>',
                    cls, nm, photo_html(c, th), E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
                    contact_html(c), ('<ul class="facts">%s</ul>' % fh if fh else ""),
                    _sec_block(c, "edu", "教育经历", th, edu_html(c)),
                    _sec_block(c, "skills", "专业技能", th, skills_html(c)),
                    open_html(c), honest_html(c, True), lead_html(c), main),)

    if lay == "center":
        cls, nm = "L-center " + th["decor_cls"], name_size(c, 16, 120)
        seal = '<p class="sealmark">%s</p>' % E(th["seal"]) if th.get("seal") else ""
        body = _one_page_sections(c, th, proj_mode="rows")
        return (fmt('<section class="page %s p3 one-pg" style="--name:%s"><header class="chead">%s%s<h1 class="name">%s</h1>'
                    '<p class="title">%s</p><p class="tagline">%s</p><p class="cline">%s</p></header><div class="drule"></div>'
                    '<main class="col body">%s%s%s%s</main></section>',
                    cls, nm, photo_html(c, th), seal, E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
                    cline_html(c), lead_html(c), body, open_html(c), honest_html(c)),)

    if lay == "block":
        cls, nm = "L-block " + th["decor_cls"], name_size(c, 15, 84)
        left = _one_page_sections(c, th, proj_mode="rows", include_skills=False, include_edu=False)
        return (fmt('<section class="page %s one-pg" style="--name:%s"><header class="bhead">%s<div class="nblock">'
                    '<h1 class="name">%s</h1><p class="nsub">%s</p></div><ul class="contact">%s</ul></header>'
                    '<div class="cols2"><div class="col c-l">%s</div><div class="col c-r">%s%s%s%s%s</div></div></section>',
                    cls, nm, photo_html(c, th), E(c["name"]), E(c.get("title", "")), contact_html(c), left,
                    lead_html(c, True), _sec_block(c, "edu", "教育经历", th, edu_html(c)),
                    _sec_block(c, "skills", "专业技能", th, skills_html(c)), open_html(c), honest_html(c, True)),)

    if lay == "time":
        cls, nm = "L-time " + th["decor_cls"], name_size(c, 15, 76)
        sub = " · ".join(x for x in (c.get("title", ""), c.get("tagline", "")) if x)
        body = _one_page_sections(c, th, proj_mode="rows", node=True)
        oh = open_html(c)
        return (fmt('<section class="page %s one-pg" style="--name:%s"><header class="tband">%s<div class="tband-tx">'
                    '<h1 class="name">%s</h1><p class="title">%s</p></div><ul class="crow inband">%s%s</ul></header>'
                    '<main class="col body"><div class="tl">%s%s%s%s</div></main></section>',
                    cls, nm, photo_html(c, th), E(c["name"]), E(sub), contact_html(c), facts_html(c),
                    lead_html(c), body, ('<div class="node">%s</div>' % oh if oh else ""), honest_html(c)),)

    if lay == "vert":
        cls = "L-vert " + th["decor_cls"]
        seal = c.get("seal") or c["name"][-1]
        strip = fmt('<aside class="vstrip"><div class="vname">%s</div><div class="vtag">%s</div>'
                    '<div class="seal">%s</div></aside>', E(c["name"]), E(c.get("tagline", "")), E(seal))
        body = _one_page_sections(c, th, proj_mode="rows")
        return (fmt('<section class="page %s one-pg"><main class="col body"><div class="idrow">%s<div><p class="title">%s</p>'
                    '<p class="tagline">%s</p></div><ul class="crow inrow">%s%s</ul></div>%s%s%s%s</main>%s</section>',
                    cls, photo_html(c, th), E(c.get("title", "")), E(c.get("tagline", "")), contact_html(c), facts_html(c),
                    lead_html(c), body, open_html(c), honest_html(c), strip),)

    if lay == "stick":
        cls, nm = "L-stick " + th["decor_cls"], name_size(c, 14, 76)
        sub = " · ".join(x for x in (c.get("title", ""), c.get("tagline", "")) if x)
        ld_in = " ".join(md(x) for x in (c.get("lead") or []) if x)
        body = _one_page_sections(c, th, proj_mode="grid")
        return (fmt('<section class="page %s one-pg" style="--name:%s"><header class="shead">%s<div class="s-tx">'
                    '<span class="tape">%s</span><p class="title">%s</p>%s</div></header>'
                    '<ul class="crow pills">%s%s</ul>%s<main class="col body">%s%s%s</main></section>',
                    cls, nm, photo_html(c, th), E(c["name"]), E(sub),
                    ('<p class="lead-in">%s</p>' % ld_in if ld_in else ""),
                    contact_html(c), facts_html(c), WAVELINE, body, open_html(c), honest_html(c)),)

    if lay == "edit":
        cls, nm = "L-edit " + th["decor_cls"], name_size(c, 22, 120)
        ex_list = c.get("extras") or []
        extras = '<p class="e-x">%s</p>' % E("、".join(ex_list)) if ex_list else ""
        main = _one_page_sections(c, th, include_skills=False, include_edu=False, use_entries=True)
        return (fmt('<section class="page %s p3 one-pg" style="--name:%s"><header class="ehead">'
                    '<div class="efolio"><span>%s</span><span>%s</span></div><h1 class="name">%s</h1>'
                    '<p class="ekick"><span class="ekick-t">%s</span><span class="ekick-s">%s</span></p></header>'
                    '<div class="erule"></div>'
                    '<div class="ecols"><aside class="col e-l">%s<ul class="contact">%s</ul>%s%s%s</aside>'
                    '<main class="col e-r">%s%s%s%s%s</main></div></section>',
                    cls, nm, "个人简历", "01 / 01", E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
                    photo_html(c, th), contact_html(c),
                    _sec_block(c, "edu", "教育经历", th, edu_html(c)),
                    _sec_block(c, "skills", "专业技能", th, skills_plain(c)), extras,
                    lead_html(c), facts_inline(c), main, _eopen_html(c), honest_html(c)),)

    # align（含公文端正红 / 石墨 / 工业橙）
    cls, nm = "L-align " + th["decor_cls"] + (" a-center" if th.get("center") else ""), name_size(c, 15, 84)
    mast = '<p class="amast">%s</p>' % E(th["mast"]) if th.get("mast") else ""
    body = _one_page_sections(c, th, proj_mode="rows")
    return (fmt('<section class="page %s p3 one-pg" style="--name:%s"><header class="ahead">%s%s'
                '<div class="a-tx"><h1 class="name">%s</h1><p class="title">%s</p><p class="tagline">%s</p>%s</div>'
                '<ul class="contact">%s</ul></header><div class="arule"></div>'
                '<main class="col body">%s%s%s%s</main></section>',
                cls, nm, mast, photo_html(c, th), E(c["name"]), E(c.get("title", "")), E(c.get("tagline", "")),
                facts_inline(c), contact_html(c), lead_html(c), body, open_html(c), honest_html(c)),)


PAGES = {"banner": banner_pages, "side": side_pages, "card": card_pages, "center": center_pages,
         "block": block_pages, "time": time_pages, "vert": vert_pages, "stick": stick_pages,
         "align": align_pages, "edit": editorial_pages}


# ---------- 样式 ----------
CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{background:#8a8a8a}
body{font-family:var(--cn);color:var(--ink);display:grid;justify-content:center;gap:6mm;padding:6mm 0}
body:target{display:block;padding:0;gap:0;background:var(--paper)}
::-webkit-scrollbar{width:0;height:0}
.page{width:210mm;height:297mm;background:var(--paper);overflow:hidden;position:relative;display:grid;grid-template-rows:minmax(0,1fr)}
.page.p2{grid-template-rows:auto minmax(0,1fr)}
.page.p3{grid-template-rows:auto auto minmax(0,1fr)}
.page>*{position:relative;z-index:1}
@media print{html,body{background:none}body{display:block;padding:0}.page{break-after:page;page-break-after:always}.page:last-child{break-after:auto;page-break-after:auto}}
b{font-weight:700}
.ic{display:inline-block;width:1em;height:1em;vertical-align:-.14em;flex:none}
.pin{margin-top:auto}
.measure .pin{margin-top:0!important}
.name,.sec-t,.card-t,.job-c,.open-t,.edu-s,.nsub,.tape,.title,.pcard .title{font-family:var(--cn-head)}

/* 装饰语言 */
.d-grid{background-image:linear-gradient(var(--gridc) 1px,transparent 1px),linear-gradient(90deg,var(--gridc) 1px,transparent 1px);background-size:6mm 6mm;background-position:13mm 13mm}
.d-dots{background-image:radial-gradient(var(--gridc) .5mm,transparent .68mm);background-size:4.4mm 4.4mm}
.d-blob::before{content:"";position:absolute;z-index:0;width:66mm;height:66mm;right:-18mm;top:-20mm;border-radius:58% 42% 55% 45%/48% 55% 45% 52%;background:var(--acc-soft)}
.d-blob::after{content:"";position:absolute;z-index:0;width:84mm;height:84mm;left:-26mm;bottom:-30mm;border-radius:45% 55% 42% 58%/55% 45% 55% 45%;background:var(--pri-soft)}
.d-burst::before{content:"";position:absolute;z-index:0;top:0;right:0;border-style:solid;border-width:0 30mm 30mm 0;border-color:transparent var(--acc-soft) transparent transparent}
.d-paper{background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/><feColorMatrix values='0 0 0 0 0.35 0 0 0 0 0.25 0 0 0 0 0.12 0 0 0 0.05 0'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}
.d-mesh .hd{background:radial-gradient(72% 130% at 94% -14%,var(--acc) 0,transparent 56%),radial-gradient(56% 110% at -4% 114%,var(--pri-deep) 0,transparent 62%),var(--pri)}
.d-soft .hd{background:linear-gradient(112deg,var(--pri) 0%,var(--pri-light) 100%)}
.d-soft .hd::after{content:"";position:absolute;right:44mm;top:-8mm;width:48mm;height:48mm;background:var(--leaf) no-repeat center/contain;opacity:.24;transform:rotate(-20deg)}
.d-flat .hd::after{content:"";position:absolute;left:0;bottom:0;width:100%;height:1.8mm;background:var(--acc)}
.d-clean .hd{box-shadow:inset 0 -.5mm 0 var(--acc)}

/* 头部：横幅 */
.hd{position:relative;display:flex;align-items:flex-end;justify-content:space-between;gap:8mm;padding:8.5mm 13mm 7.5mm;background:var(--pri);color:var(--pri-ink)}
.hd .name{font-size:var(--name);font-weight:900;line-height:1.02;letter-spacing:.07em}
.hd .title{font-size:13pt;font-weight:700;margin-top:3mm}
.hd .tagline{font-size:9.5pt;margin-top:.8mm;opacity:.92;color:inherit}
.hd .photo{width:34mm;height:34mm;margin-bottom:-15mm}
.wavetail{position:absolute;left:0;top:100%;width:100%;height:5.5mm;display:block;z-index:2}
.hd.slim{padding:5.2mm 13mm;align-items:center}
.hd.slim.paper{background:var(--paper);color:var(--ink);border-bottom:.3mm solid var(--line)}
.name-s{font-size:10.5mm;font-weight:900;letter-spacing:.07em;margin-right:5mm}
.hd.slim.paper .name-s{color:var(--pri)}
.title-s{font-size:10pt;font-weight:700;opacity:.92}
.hd.slim.paper .title-s{color:var(--muted)}
.pg{margin-left:auto;font-family:var(--latin);font-size:8pt;opacity:.85}
.hd.slim.paper .pg{color:var(--muted)}
.crow{list-style:none;display:flex;flex-wrap:wrap;align-items:center;gap:1.4mm 6.5mm;padding:3.6mm 13mm 3.2mm;min-height:15mm;background:var(--paper)}
.crow li{display:flex;align-items:center;gap:1.8mm;font-size:8.6pt;line-height:1.4}
.crow li .ic{width:3.8mm;height:3.8mm;color:var(--pri)}
.crow .fact span{color:var(--muted);margin-left:.6mm}
.crow .fact b{color:var(--pri);font-family:var(--latin);font-weight:800}
.d-wave .crow{padding-top:8mm;min-height:18.5mm}
.crow.pills{padding:3mm 13mm;min-height:0}
.crow.pills li{background:#fff;border:.4mm solid var(--pri);border-radius:999px;padding:1mm 3.2mm;color:var(--pri);font-weight:700}
.crow.pills .fact span{color:var(--ink);font-weight:500}

/* 照片：永远彩色 */
.photo{overflow:hidden;background:#fff;flex:none}
.photo img{width:100%;height:100%;object-fit:cover;display:block}
.ph-circle{border-radius:50%}
.ph-squircle{border-radius:30%}
.ph-rounded{border-radius:16%}
.ph-square{border-radius:7%}
.ph-arch{border-radius:50% 50% 12% 12%/42% 42% 12% 12%}
.ph-hex{clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)}
.ph-blob{border-radius:58% 42% 55% 45%/48% 55% 45% 52%}
.ring{border:1.1mm solid #fff}
.ring-pri{border:1.1mm solid var(--pri-mid)}
.ring-acc{border:1.1mm solid var(--acc)}
.off{box-shadow:2.4mm 2.4mm 0 var(--acc-soft)}

/* 栏目标题 */
.sec{display:flex;align-items:center;gap:2.6mm;margin:var(--sec-mt,5mm) 0 2.8mm;font-size:11.5pt;font-weight:800;line-height:1.2}
.sec-ic{display:grid;place-items:center;width:7mm;height:7mm;border-radius:var(--r-card);background:var(--pri);color:var(--pri-ink);flex:none}
.sec-ic .ic{width:4.2mm;height:4.2mm}
.sec-rule{flex:1;border-top:.3mm solid var(--line)}
.h-bar .sec-ic{display:none}
.h-bar::before{content:"";width:1.8mm;height:6.5mm;background:var(--pri);border-radius:var(--r-card)}
.h-underline{width:fit-content;padding-bottom:1.5mm;box-shadow:inset 0 -1.2mm 0 var(--acc)}
.h-underline .sec-rule{display:none}
.h-pill{width:fit-content;background:var(--pri);color:var(--pri-ink);border-radius:999px;padding:1.1mm 6.5mm 1.1mm 1.5mm}
.h-pill .sec-ic{background:var(--pri-ink);color:var(--pri);border-radius:999px}
.h-pill .sec-rule{display:none}
.h-num .sec-ic{background:none;border:.45mm solid var(--pri);color:var(--pri);border-radius:50%;width:7.6mm;height:7.6mm}
.h-center{justify-content:center}
.h-center::before{content:"";width:12mm;border-top:.3mm solid var(--pri-mid)}
.h-center .sec-rule{flex:none;width:12mm;border-top:.3mm solid var(--pri-mid)}
.h-brush{font-family:var(--cn-serif);letter-spacing:.22em}
.h-brush .sec-ic{background:var(--acc);color:var(--acc-ink);border-radius:1mm;width:6.8mm;height:6.8mm}
.h-brush .sec-rule{border-top:none;height:.9mm;background:linear-gradient(90deg,var(--ink) 0,var(--ink) 38%,transparent 100%);opacity:.75;align-self:center;margin-top:1mm}
.h-tag{width:fit-content;background:var(--acc-soft);border:.4mm solid var(--acc);border-radius:999px;padding:.7mm 4.6mm .7mm 1.2mm;transform:rotate(-1.4deg)}
.h-tag .sec-ic{background:var(--acc);color:var(--acc-ink);border-radius:999px}
.h-tag .sec-rule{display:none}

/* 标签、技能、教育、开源 */
.grp{margin-bottom:2.8mm}
.grp-h{display:flex;align-items:center;gap:1.8mm;font-size:8.6pt;font-weight:800;margin-bottom:1.3mm}
.grp-h .ic{width:3.8mm;height:3.8mm;color:var(--pri)}
.chips{display:flex;flex-wrap:wrap;gap:1.4mm}
.chip{display:inline-flex;align-items:center;gap:1.3mm;font-size:7.8pt;line-height:1.25;padding:1mm 2.3mm;border-radius:var(--r-chip);background:var(--chip-bg);border:var(--chip-bd);max-width:100%;color:var(--chip-ink)}
.chip .ctile{display:grid;place-items:center;width:4.6mm;height:4.6mm;border-radius:1.2mm;background:#fff;flex:none}
.chip .ctile .ic{width:3.2mm;height:3.2mm}
.gtile{display:grid;place-items:center;width:4.4mm;height:4.4mm;border-radius:1mm;background:#fff;flex:none}
.gtile .ic{width:3.1mm;height:3.1mm}
.edu-i{padding:2.3mm 0;border-top:.3mm solid var(--line)}
.edu-i:first-child{border-top:0;padding-top:.4mm}
.edu-s{font-size:9.4pt;font-weight:800}
.edu-d{font-size:8.2pt;color:var(--muted);margin-top:.6mm}
.edu-y{font-size:7.8pt;color:var(--muted);margin-top:.4mm;font-family:var(--latin)}
.honest{font-size:8pt;line-height:1.6;color:var(--muted);margin-top:4mm;padding-top:2.6mm;border-top:.3mm solid var(--line)}
.open{background:var(--card-bg);border:var(--card-bd);box-shadow:var(--card-sh);border-radius:var(--r-card);padding:3.6mm 4mm;color:var(--ink)}
.open-h{display:flex;align-items:center;gap:2.8mm}
.open-ic{display:grid;place-items:center;width:7.4mm;height:7.4mm;border-radius:var(--r-card);background:var(--pri);color:var(--pri-ink);flex:none}
.open-ic .ic{width:4.2mm;height:4.2mm}
.open-t{font-size:10pt;font-weight:800}
.open-d{font-size:8.2pt;line-height:1.55;color:var(--muted);margin-top:1.8mm}
.open-u{font-size:7.6pt;color:var(--pri);margin-top:1mm;font-family:var(--latin)}

/* 正文 */
.body{padding:5.5mm 13mm 8mm;min-height:0}
.lead{font-size:9.3pt;line-height:1.56}
.lead p+p{margin-top:1.2mm}
.facts{list-style:none;display:flex;flex-direction:column;justify-content:flex-end;gap:1.4mm}
.facts .fact{display:flex;flex-direction:column}
.facts b{color:var(--pri);font-family:var(--latin);font-weight:800;font-size:9.4pt;line-height:1.2}
.facts span{font-size:7.4pt;color:var(--muted);line-height:1.3}
.contact{list-style:none}
.contact li{display:flex;align-items:center;gap:2mm;font-size:8.5pt;line-height:2.05}
.contact li .ic{width:3.8mm;height:3.8mm;color:var(--pri)}
.title{font-size:11.5pt;font-weight:700;line-height:1.35}
.tagline{font-size:8.8pt;color:var(--muted);margin-top:.8mm}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:3.4mm}
.trio{display:grid;grid-template-columns:1.3fr 1fr .8fr;gap:3.4mm;margin-top:3.4mm}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:3.4mm;margin-top:3.4mm}
.box{background:var(--card-bg);border:var(--card-bd);box-shadow:var(--card-sh);border-radius:var(--r-card);padding:3.4mm 4.2mm 3.6mm;color:var(--ink)}
.box>.sec:first-child{margin-top:0}
.box .open{background:none;border:0;box-shadow:none;padding:0}
.box .honest{margin-top:2.6mm;padding-top:2.2mm;font-size:7.8pt}
.leadbox{font-size:9.2pt;line-height:1.6}
.card{background:var(--card-bg);border:var(--card-bd);box-shadow:var(--card-sh);border-radius:var(--r-card);padding:3.8mm 4.6mm 3.6mm;break-inside:avoid;color:var(--ink)}
.card.narrow{padding:3.1mm 3.7mm 2.9mm}
.card-h{display:flex;align-items:center;gap:3mm;flex-wrap:wrap;row-gap:.8mm}
.card-t{font-size:11pt;font-weight:800}
.card-k{font-size:8pt;color:var(--muted);flex:1;line-height:1.3}
.card.narrow .card-k{order:3;flex-basis:100%}
.stamp{font-size:7.2pt;font-weight:700;line-height:1;padding:1.1mm 2.8mm;border-radius:999px;background:var(--acc-soft);color:var(--ink);white-space:nowrap}
.stack>.card{margin-bottom:3.6mm}
.stack>.card:last-child{margin-bottom:0}
.dg{display:block;width:100%;height:auto;margin:2.4mm 0 2.2mm}
.dg.lanes{margin:1.6mm 0 3.4mm}
.pts{list-style:none}
.pts li{position:relative;padding-left:4.4mm;font-size:9.1pt;line-height:1.52;margin-top:1mm}
.pts li::before{content:"";position:absolute;left:.5mm;top:.7em;width:1.5mm;height:1.5mm;background:var(--pri);border-radius:50%}
.b-dash .pts li::before{width:2.6mm;height:.5mm;top:.95em;border-radius:1mm}
.b-check .pts li::before{width:1.5mm;height:.9mm;top:.74em;border:.38mm solid var(--pri);border-top:0;border-right:0;background:none;border-radius:0;transform:rotate(-48deg)}
.b-ring .pts li::before{background:none;border:.4mm solid var(--pri);width:1.7mm;height:1.7mm}
.flowline{display:flex;flex-wrap:wrap;align-items:center;gap:1.3mm;margin:2.2mm 0 2mm}
.fl-in,.fl-out{font-size:7.8pt;line-height:1;padding:1.15mm 2.2mm;border-radius:var(--r-card);background:var(--pill);border:.25mm solid var(--line);white-space:nowrap}
.fl-core{font-size:8pt;font-weight:800;line-height:1;padding:1.35mm 2.6mm;border-radius:var(--r-card);background:var(--acc);color:var(--acc-ink);white-space:nowrap}
.fl-a{display:inline-flex;color:var(--pri)}
.fl-a .ic{width:3.6mm;height:3.6mm}

/* 工作经历与图表 */
.job{padding:3.4mm 0 3.2mm;border-top:.3mm solid var(--line)}
.job:first-child{border-top:0;padding-top:1mm}
.job-h{display:flex;align-items:baseline;justify-content:space-between;gap:4mm}
.job-c{font-size:11pt;font-weight:800}
.job-r{font-size:9.5pt;color:var(--muted);margin-left:2.2mm}
.job-y{font-family:var(--latin);font-size:8.2pt;font-weight:700;color:var(--pri);white-space:nowrap}
.job-i{font-size:8.5pt;color:var(--muted);line-height:1.55;margin-top:1mm}
.job.mini{padding:2mm 0;border-top:.3mm solid var(--line)}
.job.mini .job-c{font-size:9.6pt}
.job.mini .job-h{margin-bottom:.4mm}
.jtail{display:grid;grid-template-columns:.85fr 1.15fr;gap:5mm;margin-top:3.4mm;padding-top:3.2mm;border-top:.3mm solid var(--line)}
.figs{padding:3mm 4mm 3.2mm;border-radius:var(--r-card);background:var(--pri-soft)}
.figs-t{font-size:9pt;font-weight:800;margin-bottom:2.2mm;color:var(--pri)}
.fig{display:grid;grid-template-columns:38mm 1fr 19mm;align-items:center;gap:3mm;margin-top:1.2mm}
.fig-l{font-size:8.4pt;line-height:1.3}
.fig-tr{height:3.2mm;background:var(--pri-mid);border-radius:999px;overflow:hidden}
.fig-f{height:100%;background:var(--pri);border-radius:999px}
.fig-v{font-family:var(--latin);font-size:9.2pt;font-weight:800;text-align:right;white-space:nowrap;color:var(--pri)}
.skills-cols4{columns:4;column-gap:6mm}
.skills-cols4 .grp{break-inside:avoid}

/* 构图一：横幅 */
.L-banner{grid-template-rows:auto auto minmax(0,1fr)}

/* 构图二：侧栏 */
.L-side{grid-template-columns:var(--side-w,66mm) 1fr}
.L-side.side-r{grid-template-columns:1fr var(--side-w,66mm)}
.L-side.side-r .side{order:2}
.side{background:var(--pri);color:var(--pri-ink);padding:11mm 8mm 9.5mm;display:flex;flex-direction:column;
  --ink:var(--pri-ink);--muted:var(--side-muted);--line:var(--side-line);--accent:var(--side-acc);
  --acc-soft:var(--side-panel);--pill:var(--side-panel);--pri-soft:var(--side-panel);--pri-mid:var(--side-line)}
.side .sec{font-size:10pt}
.side .sec-ic,.side .open-ic{background:var(--pri-ink);color:var(--pri)}
.side .h-pill{background:var(--pri-ink);color:var(--pri)}
.side .h-pill .sec-ic{background:var(--pri);color:var(--pri-ink)}
.side .h-bar::before{background:var(--pri-ink)}
.side .h-num .sec-ic{background:none;border-color:var(--pri-ink);color:var(--pri-ink)}
.side .h-center::before,.side .h-center .sec-rule{border-color:var(--side-line)}
.side .h-brush .sec-ic{background:var(--acc);color:var(--pri)}
.side .facts b,.side .contact li .ic,.side .grp-h .ic,.side .fl-a,.side .open-u{color:var(--pri-ink)}
.side .open{background:var(--side-panel);border:.3mm solid var(--side-line);box-shadow:none;color:var(--pri-ink)}
.side .open-d{color:var(--side-muted)}
.side .open-u{color:var(--pri-ink)}
.side .lanes rect[style*="--pri"]{fill:var(--pri-ink)}
.side .id{display:flex;align-items:flex-end;gap:4mm}
.side .id .photo{width:30mm;height:39mm;flex:none}
.side .id .facts{margin-left:auto}
.side .id+.name{margin-top:6.5mm}
.side .name{font-size:var(--name);font-weight:900;line-height:1.04;letter-spacing:.04em}
.side .contact+.sec{margin-top:7mm;padding-top:1mm;border-top:.3mm solid var(--line)}
.side .lead{font-size:8.8pt;line-height:1.72}
.side .main{padding:10.5mm 12mm 9mm 11mm}
.L-side.side-r .main{padding:10.5mm 11mm 9mm 12mm}
.side .main>.sec:first-child{margin-top:0}
.side .honest{margin-top:5mm}
.side .honest.pin{margin-top:auto}

/* 双栏 */
.cols{display:grid;grid-template-columns:82mm 1fr;min-height:0}
.c-a{padding:9mm 6.5mm 9mm 13mm;display:flex;flex-direction:column;border-right:.3mm solid var(--line)}
.c-b{padding:9mm 13mm 9mm 9.5mm}
.c-a .sec,.c-r .sec{font-size:10.4pt}
.c-b>.sec:first-child,.c-a>.sec:first-child{margin-top:0}
.cols.c-card{grid-template-columns:76mm 1fr}
.cols.c-card .c-a{border-right:0;padding:9mm 5mm 9mm 9mm}
.cols.c-card .c-b{border-left:.3mm solid var(--line)}

/* 构图三：名片 */
.pcard{background:#fff;border:var(--card-bd);box-shadow:var(--card-sh);border-radius:var(--r-card);padding:7mm 6mm 6.5mm;text-align:center;margin-bottom:6.5mm;color:var(--ink)}
.pcard .photo{width:34mm;height:34mm;margin:0 auto}
.pcard .name{font-size:var(--name);font-weight:900;letter-spacing:.12em;text-indent:.12em;margin-top:4.2mm;line-height:1.15}
.pcard .title{color:var(--pri);margin-top:1.2mm}
.pcard .contact{margin-top:3.6mm;text-align:left}
.pcard .facts{flex-direction:row;justify-content:center;gap:4.5mm;margin-top:2.4mm;border-top:.3mm solid var(--line);padding-top:2.6mm}
.pcard .facts .fact{align-items:center}

/* 构图四：居中 */
.chead{position:relative;padding:7mm 13mm 3.5mm;text-align:center;background:var(--paper)}
.chead .photo{width:21mm;height:21mm;margin:0 auto}
.chead .name{font-size:var(--name);font-weight:900;letter-spacing:.22em;text-indent:.22em;color:var(--pri);margin-top:2.5mm;line-height:1.15}
.chead .title{font-size:12pt;letter-spacing:.08em;margin-top:.8mm}
.chead .cline{display:flex;flex-wrap:wrap;justify-content:center;gap:1.2mm 6mm;margin-top:2mm;font-size:8.6pt}
.chead .cline span{display:inline-flex;align-items:center;gap:1.6mm}
.chead .cline .ic{width:3.8mm;height:3.8mm;color:var(--pri)}
.chead.slim{padding:6mm 13mm 4mm}
.chead.slim .name-s{color:var(--pri);font-size:11mm}
.chead.slim .title-s{color:var(--muted)}
.drule{height:1.4mm;margin:1.6mm 13mm 0;border-radius:1mm;background:linear-gradient(var(--acc),var(--acc)) center top/22mm 1.1mm no-repeat,linear-gradient(var(--line),var(--line)) center .45mm/100% .25mm no-repeat}
.L-center .body{padding:5.5mm 14mm 8mm}
.sealmark{position:absolute;right:13mm;top:11mm;width:11mm;height:11mm;border:.6mm solid var(--acc);color:var(--acc);border-radius:1mm;display:grid;place-items:center;font-family:var(--cn-serif);font-weight:700;font-size:6.6mm}

/* 构图五：色块名 */
.bhead{display:flex;align-items:flex-start;gap:6.5mm;padding:11mm 13mm 6.5mm;background:var(--paper)}
.bhead .photo{width:30mm;height:30mm}
.nblock{margin-top:.6mm}
.nblock .name{display:inline-block;background:var(--pri);color:var(--pri-ink);font-size:var(--name);font-weight:900;letter-spacing:.14em;line-height:1;padding:3.4mm 6.5mm 3.4mm 4mm;border-radius:var(--r-card)}
.nblock .nsub{color:var(--pri);font-size:11pt;font-weight:800;letter-spacing:.16em;margin-top:2.4mm;padding-left:4.2mm}
.bhead .contact{margin-left:auto;min-width:56mm}
.bhead .contact li{justify-content:flex-end}
.cols2{display:grid;grid-template-columns:1.7fr 1fr;min-height:0}
.cols2.wide{grid-template-columns:1.55fr 1fr}
.c-l{padding:2mm 8mm 9mm 13mm}
.c-r{padding:2mm 13mm 9mm 8mm;display:flex;flex-direction:column}
.c-l>.sec:first-child,.c-r>.sec:first-child,.c-r>.dg:first-child{margin-top:0}
.c-l .leadbox{margin-bottom:5mm}

/* 构图六：时间轴 */
.tband{display:flex;align-items:center;gap:6.5mm;padding:8mm 13mm;background:var(--pri);color:var(--pri-ink)}
.tband .photo{width:27mm;height:27mm}
.tband .name{font-size:var(--name);font-weight:900;letter-spacing:.08em;line-height:1.1}
.tband .title{margin-top:.8mm;opacity:.94}
.crow.inband{margin-left:auto;padding:0;min-height:0;background:none;flex-direction:column;align-items:flex-end;gap:.6mm}
.crow.inband li,.crow.inband li .ic,.crow.inband .fact span,.crow.inband .fact b{color:var(--pri-ink)}
.tl{position:relative}
.tl::before{content:"";position:absolute;left:2.5mm;top:4mm;bottom:4mm;width:.6mm;background:var(--pri-mid);border-radius:1mm}
.tl>*{position:relative;padding-left:10mm}
.tl>.node::before{content:"";position:absolute;left:0;top:1.4mm;width:5.6mm;height:5.6mm;border-radius:50%;background:var(--pri);box-shadow:0 0 0 1.3mm var(--paper)}
.tl>.node>.open{margin-top:1.4mm}
.tl .rows>.card{position:relative;background:none;border:0;box-shadow:none;padding:2mm 0 3mm;--pill:var(--pri-soft)}
.tl .rows>.card::before{content:"";position:absolute;left:-8.4mm;top:4.4mm;width:2.3mm;height:2.3mm;border-radius:50%;background:var(--pri)}
.tl .job{position:relative;padding-left:10mm}
.tl .job::before{content:"";position:absolute;left:1.5mm;top:5.4mm;width:2.4mm;height:2.4mm;border-radius:50%;background:var(--pri)}
.tl .jtail .job{padding-left:0}
.tl .jtail .job::before{display:none}

/* 构图七：竖排 */
.L-vert{grid-template-columns:1fr 24mm}
.vstrip{background:var(--pri);color:var(--pri-ink);display:flex;flex-direction:column;align-items:center;padding:10mm 0 8mm}
.vname{writing-mode:vertical-rl;font-family:var(--cn-serif);font-size:15mm;font-weight:900;letter-spacing:.3em;line-height:1}
.vtag{writing-mode:vertical-rl;font-size:8.4pt;letter-spacing:.26em;margin-top:7mm;opacity:.92}
.seal{margin-top:auto;width:12mm;height:12mm;border:.6mm solid var(--pri-ink);border-radius:1mm;display:grid;place-items:center;font-family:var(--cn-serif);font-size:7.4mm;font-weight:700;line-height:1}
.L-vert .body{padding:8mm 7mm 8mm 13mm}
.idrow{display:flex;align-items:center;gap:5.5mm}
.idrow .photo{width:26mm;height:26mm}
.idrow .title{color:var(--pri);font-size:12pt}
.idrow .crow{margin-left:auto;padding:0;min-height:0;flex-direction:column;align-items:flex-end;gap:.6mm}

/* 构图八：贴纸 */
.shead{display:flex;align-items:center;gap:8.5mm;padding:10mm 13mm 5mm;background:var(--paper)}
.shead .photo{width:36mm;height:36mm}
.tape{display:inline-block;background:var(--acc);color:var(--acc-ink);font-size:var(--name);font-weight:900;letter-spacing:.16em;line-height:1;padding:2.8mm 7mm 3mm 8.6mm;border-radius:1.8mm;transform:rotate(-2deg);box-shadow:0 1.6mm 0 var(--acc-soft)}
.shead .title{font-size:12.5pt;font-weight:800;margin-top:4.4mm;color:var(--pri)}
.shead .lead-in{font-size:9pt;line-height:1.6;color:var(--muted);margin-top:1.4mm}
.waveline{display:block;width:184mm;height:2.6mm;margin:2.2mm 13mm 0}
.shead.slim{padding:6.5mm 13mm 2.5mm}
.shead.slim .tape{font-size:9mm;padding:1.4mm 5mm 1.6mm 6mm}
.shead.slim .title-s{margin-left:5mm}

/* 量尺后的构图微调 */
.L-banner .pts li,.L-center .pts li,.L-vert .pts li,.L-time .pts li{font-size:9pt;line-height:1.5}
.L-time .jtail .pts li{font-size:8.6pt;line-height:1.46}
.L-banner .body{padding-bottom:5mm}
.L-banner .trio{margin-top:2.2mm}
.L-banner .lead{font-size:9pt;line-height:1.5}
.L-banner .grid2{gap:3mm}
.d-wave .crow{padding-top:7.2mm;min-height:17.5mm}
.L-center .body{padding:5mm 14mm 7mm}
.L-vert .body{padding:7mm 7mm 7mm 13mm}
.L-card .c-b .job,.L-banner .c-b .job{padding:3mm 0 2.8mm}
.L-time .tl>.sec{margin-top:4.6mm}
.edu-duo .edu{display:grid;grid-template-columns:1fr 1fr;column-gap:8mm}

/* v4量尺第二轮：溢出页定点压缩（只动第2页与横幅内距，不碰第1页节奏） */
.L-time.p2 .body{padding-bottom:5.5mm}
.L-time.p2 .tl>.sec{margin-top:3mm;margin-bottom:2.2mm}
.L-time.p2 .pts li{font-size:8.6pt;line-height:1.46;margin-top:.8mm}
.L-time.p2 .job{padding:2.4mm 0 2.2mm}
.L-time.p2 .job-i{font-size:8.2pt;line-height:1.5}
.L-time.p2 .jtail{margin-top:2.4mm;padding-top:2.4mm}
.L-time.p2 .job.mini{padding:1.6mm 0}
.L-time.p2 .job.mini .pts li{font-size:8.2pt;line-height:1.42}
.L-time.p2 .figs{padding:2.2mm 3.4mm 2.4mm}
.L-time.p2 .fig{margin-top:.7mm}
.L-time.p2 .figs-t{margin-bottom:1.4mm}
.L-time.p2 .grp{margin-bottom:2mm}
.L-time.p2 .grp-h{margin-bottom:1mm}
.L-time.p2 .chip{font-size:7.4pt;padding:.85mm 2mm}
.L-time.p2 .chips{gap:1.1mm}
.L-time.p2 .edu-i{padding:1.6mm 0}
.L-time.p2 .honest{margin-top:2.4mm;padding-top:2mm}
.L-center.p2 .jtail{margin-top:2.6mm;padding-top:2.4mm}
.L-center.p2 .job{padding:2.8mm 0 2.6mm}
.L-center.p2 .honest{margin-top:2.6mm;padding-top:2mm}
.L-center.p2 .sec{margin-top:3mm;margin-bottom:2.2mm}
.L-center.p2 .pts li{font-size:8.6pt;line-height:1.46;margin-top:.8mm}
.L-center.p2 .job-i{font-size:8.2pt;line-height:1.5}
.L-center.p2 .grp{margin-bottom:2mm}
.L-center.p2 .grp-h{margin-bottom:1mm}
.L-center.p2 .chip{font-size:7.4pt;padding:.85mm 2mm}
.L-center.p2 .chips{gap:1.1mm}
.L-center .lead{font-size:9pt;line-height:1.5}
.L-center .sec{margin-top:4mm}
.L-center .card.narrow{padding:2.8mm 3.4mm 2.6mm}
.L-center .flowline{margin:1.8mm 0 1.6mm}
.L-center .pts li{margin-top:.8mm}
.L-center .duo{margin-top:2.6mm}
.L-center .box{padding:3mm 3.8mm 3.2mm}
.L-time{grid-template-rows:auto minmax(0,1fr)}
.L-stick{grid-template-rows:auto auto minmax(0,1fr)}
.L-stick .shead{padding:8mm 13mm 4mm}
.L-stick .crow.pills{padding:2.4mm 13mm}
.L-stick .lead{font-size:9pt;line-height:1.5}
.L-stick .card.narrow{padding:2.8mm 3.4mm 2.6mm}
.L-stick .flowline{margin:1.8mm 0 1.6mm}
.L-stick .pts li{margin-top:.8mm}
.L-stick .trio{margin-top:2.6mm}
.L-stick .box{padding:3mm 3.8mm 3.2mm}
.L-block{grid-template-rows:auto minmax(0,1fr)}
.L-banner .card.narrow{padding:2.8mm 3.4mm 2.6mm}
.L-banner .flowline{margin:1.8mm 0 1.6mm}
.L-banner .pts li{margin-top:.8mm}
.L-banner .trio .box{padding:3mm 3.8mm 3.2mm}
.L-banner .box .honest{margin-top:2mm;padding-top:1.8mm}

/* 构图九：左齐抬头 */
.L-align .hd.slim{border-bottom:0}
.ahead{display:flex;align-items:flex-end;gap:7mm;padding:10mm 13mm 5.5mm;background:var(--paper)}
.ahead .photo{width:26mm;height:33mm}
.ahead .a-tx{flex:1;min-width:0}
.ahead .name{font-size:var(--name);font-weight:900;line-height:1.04;letter-spacing:.06em}
.ahead .title{font-size:13pt;margin-top:2.4mm}
.a-facts{display:flex;flex-wrap:wrap;align-items:baseline;gap:.8mm 0;font-size:8.6pt;color:var(--muted)}
.a-facts span{white-space:nowrap}
.a-facts span+span::before{content:"·";margin:0 4.2mm;opacity:.55}
.a-facts b{color:var(--pri);font-family:var(--latin);font-weight:800;margin-left:.9mm}
.a-facts span:has(>b:first-child) b{margin-left:0;margin-right:.9mm}
.ahead .a-facts{margin-top:2.6mm}
.ahead .contact{margin-left:auto;min-width:60mm;padding-bottom:.5mm}
.ahead .contact li{justify-content:flex-end;line-height:1.95}
.arule{height:.45mm;background:var(--pri);margin:0 13mm}
.d-redrule .arule{height:1mm}
.d-redrule .arule::after{content:"";display:block;height:.3mm;margin-top:.8mm;background:var(--pri)}
.d-stripe .arule{height:2.2mm;background:repeating-linear-gradient(135deg,var(--acc) 0 2.4mm,var(--ink) 2.4mm 4.8mm)}
.arule.slim{height:.3mm;opacity:.55}
.d-redrule .arule.slim{height:.5mm;opacity:1}
.d-redrule .arule.slim::after{height:.25mm;margin-top:.6mm}
.d-stripe .arule.slim{height:1.2mm;opacity:1}
.amast{width:100%;text-align:center;font-family:var(--cn-serif);font-size:12pt;font-weight:700;letter-spacing:.5em;text-indent:.5em;color:var(--pri)}
.L-align.a-center .ahead{flex-direction:column;align-items:center;gap:0;padding-top:7mm;text-align:center}
.L-align.a-center .ahead .photo{width:24mm;height:30mm;margin:2.8mm 0 3.2mm}
.L-align.a-center .a-tx{flex:none}
.L-align.a-center .a-facts{justify-content:center}
.L-align.a-center .contact{display:flex;flex-direction:row;flex-wrap:wrap;justify-content:center;column-gap:7mm;margin:2.2mm 0 0;min-width:0;padding-bottom:0}
.L-align.a-center .contact li{justify-content:center;line-height:1.9}
.L-align.a-center .duo .box{background:none;border:0;box-shadow:none;padding:0;border-top:.3mm solid var(--line)}
.L-align .body{padding:5mm 13mm 7mm}
.L-align .lead{font-size:9.4pt;line-height:1.58}
.L-align .rows>.card{background:none;border:0;box-shadow:none;padding:2.4mm 0 2.6mm;border-top:.3mm solid var(--line)}
.L-align .rows>.card:first-child{border-top:0;padding-top:0}
.L-align .rows .card-h{margin-bottom:.2mm}
.L-align .rows .flowline{margin:1.5mm 0 1.2mm}
.L-align .duo{margin-top:3.6mm}

/* 构图十：杂志 */
.L-edit .hd.slim{border-bottom:0}
.L-edit .hd.slim .name-s,.L-edit .pg{font-family:var(--cn-head)}
.ehead{padding:7mm 13mm 4mm;background:var(--paper)}
.efolio{display:flex;justify-content:space-between;align-items:baseline;font-family:var(--latin);font-size:8.4pt;color:var(--muted);padding-bottom:2.6mm;border-bottom:.3mm solid var(--line)}
.ehead .name{font-size:var(--name);font-weight:900;line-height:1;letter-spacing:.04em;margin-top:4mm}
.ehead .ekick{display:flex;align-items:baseline;flex-wrap:wrap;gap:.8mm 4mm;margin-top:2.6mm;font-size:12.5pt}
.ehead .ekick-t{font-weight:800}
.ehead .ekick-s{color:var(--muted)}
.erule{height:1.1mm;background:var(--pri);margin:0 13mm}
.erule.slim{height:.4mm;opacity:.6}
.ecols{display:grid;grid-template-columns:62mm 1fr;min-height:0}
.e-l{padding:6mm 7mm 8mm 13mm;display:flex;flex-direction:column;border-right:.3mm solid var(--line)}
.e-r{padding:6mm 13mm 8mm 8mm;display:flex;flex-direction:column}
.L-edit .photo{width:34mm;height:34mm;border:0;border-radius:0;box-shadow:none;clip-path:none;margin-bottom:4mm}
.e-l .contact li{font-size:8.8pt;line-height:1.6}
.e-r .a-facts{margin-top:2.2mm;font-size:9.4pt}
.e-r .edu{margin-top:3mm}
.el-g{padding:1.8mm 0;border-top:.3mm solid var(--line)}
.el-g:first-child{border-top:0;padding-top:0}
.el-h{font-size:9.4pt;font-weight:800}
.el-i{font-size:8.6pt;line-height:1.6;color:var(--muted);margin-top:.6mm}
.e-x{font-size:8.8pt;line-height:1.6;color:var(--muted);margin-top:3mm;padding-top:2.2mm;border-top:.3mm solid var(--line)}
.eopen{padding-top:2.2mm;border-top:.3mm solid var(--line)}
.eopen-t{font-size:10pt;font-weight:900}
.eopen-d{font-size:8.4pt;line-height:1.55;color:var(--muted);margin-top:.8mm}
.eopen-u{font-family:var(--latin);font-size:7.8pt;margin-top:.6mm}
.L-edit .body{padding:6mm 13mm 8mm}
.ecols2{display:grid;grid-template-columns:1fr 52mm;column-gap:8mm;align-items:start}
.ecols2 .e-x{margin-top:0;border-top:0;padding-top:0}
.L-edit .honest{border-top:0;padding-top:0;margin-top:1.2mm}
.L-edit .lead{font-size:10.6pt;line-height:1.62;font-weight:500}
.ent{display:grid;grid-template-columns:11mm 1fr;column-gap:4mm;padding:3.2mm 0;border-top:.3mm solid var(--line)}
.ent:first-child{border-top:0;padding-top:0}
.ent-no{font-family:var(--latin);font-size:15pt;font-weight:700;line-height:1.1;color:var(--acc);font-variant-numeric:tabular-nums}
.ent-h{display:flex;align-items:baseline;flex-wrap:wrap;gap:.6mm 3mm}
.ent-t{font-size:12.5pt;font-weight:900;font-family:var(--cn-head)}
.ent-k{font-size:8.2pt;color:var(--muted)}
.ent-s{margin-left:auto;font-size:7.6pt;font-weight:700;color:var(--acc)}
.ent .flowline{margin:1.6mm 0 1.4mm}
.L-edit .pts li{font-size:8.8pt;line-height:1.5}
.d-marks .ehead,.d-marks .hd{background:none}
.d-marks::before,.d-marks::after{content:"";position:absolute;z-index:0;width:5mm;height:5mm}
.d-marks::before{left:5mm;top:5mm;border-left:.25mm solid var(--pri-mid);border-top:.25mm solid var(--pri-mid)}
.d-marks::after{right:5mm;bottom:5mm;border-right:.25mm solid var(--pri-mid);border-bottom:.25mm solid var(--pri-mid)}

/* 节标：无图标（公文、学术、极简） */
.h-plain .sec-ic{display:none}
.h-plain{letter-spacing:.08em}
.h-plain .sec-rule{border-top:.35mm solid var(--pri-mid)}
"""



def vars_css(th):
    v = th["_v"]
    latin = LATIN[th.get("latin")]
    lat = ('"%s",' % latin[0]) if latin else ""
    serif_th = th.get("cn") == "serif"
    sans = lat + '"Noto Sans SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif'
    serif = lat + '"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif'
    body, head = (serif, serif) if serif_th else (sans, serif if th.get("head_serif") else sans)
    leaf = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>"
            "<path fill='none' stroke='%23fff' stroke-width='1.1' d='M12 2C6.5 7.5 4.5 13.5 12 22C19.5 13.5 17.5 7.5 12 2Z"
            "M12 6.2V18.4M12 11L8.6 9.2M12 14.2L15.4 12.2'/></svg>\")")
    toks = [("--paper", v["paper"]), ("--ink", v["ink"]), ("--muted", v["muted"]), ("--line", v["line"]),
            ("--gridc", v["gridc"]), ("--pri", v["pri"]), ("--pri-ink", v["pri-ink"]),
            ("--pri-soft", v["pri-soft"]), ("--pri-mid", v["pri-mid"]), ("--pri-deep", v["pri-deep"]),
            ("--pri-light", v["pri-light"]), ("--acc", v["acc"]), ("--acc-ink", v["acc-ink"]),
            ("--acc-soft", v["acc-soft"]), ("--side-line", v["side-line"]), ("--side-muted", v["side-muted"]),
            ("--side-panel", v["side-panel"]), ("--side-acc", v["side-acc"]),
            ("--card-bg", v["card-bg"]), ("--card-bd", v["card-bd"]), ("--card-sh", v["card-sh"]),
            ("--pill", v["pill"]), ("--chip-bg", v["chip-bg"]), ("--chip-bd", v["chip-bd"]), ("--chip-ink", v["chip-ink"]),
            ("--r-chip", v["r-chip"]), ("--r-card", v["r-card"]),
            ("--cn", body), ("--cn-head", head), ("--cn-serif", serif),
            ("--latin", '"%s"' % latin[0] if latin else "inherit"), ("--leaf", leaf)]
    return ":root{" + ";".join("%s:%s" % kv for kv in toks) + "}"


MEASURE = (
    "<script>(function(){var pages=document.querySelectorAll('.page');for(var i=0;i<pages.length;i++){"
    "var p=pages[i];p.className+=' measure';var pr=p.getBoundingClientRect();"
    "var cols=p.querySelectorAll('.col');for(var j=0;j<cols.length;j++){var c=cols[j],last=c.lastElementChild;"
    "if(!last)continue;var b=last.getBoundingClientRect().bottom;"
    "c.setAttribute('data-fill',((b-pr.top)/pr.height*100).toFixed(1));"
    "if(b>pr.bottom-6)c.setAttribute('data-over','1');}}})();</script>"
)

# 密度档：换人换内容量时的自适应。量尺超标→tight，大面积半空→roomy。
DENSITY_CSS = {
    "tight": (".d-tight .pts li{font-size:8.6pt;line-height:1.44;margin-top:.7mm}"
              ".d-tight .job{padding:2.6mm 0 2.4mm}.d-tight .job.mini{padding:1.6mm 0}"
              ".d-tight .job-i{font-size:8.2pt;line-height:1.5}"
              ".d-tight .jtail{margin-top:2.4mm;padding-top:2.4mm}"
              ".d-tight .sec{margin-top:3.2mm;margin-bottom:2.2mm}"
              ".d-tight .card.narrow{padding:2.7mm 3.3mm 2.5mm}"
              ".d-tight .stack>.card{margin-bottom:2.8mm}"
              ".d-tight .grid2{gap:2.8mm}.d-tight .duo,.d-tight .trio{margin-top:2.6mm;gap:2.8mm}"
              ".d-tight .grp{margin-bottom:2mm}.d-tight .grp-h{margin-bottom:1mm}"
              ".d-tight .chip{font-size:7.4pt;padding:.85mm 2mm}.d-tight .chips{gap:1.1mm}"
              ".d-tight .edu-i{padding:1.8mm 0}"
              ".d-tight .lead,.d-tight .leadbox{font-size:9pt;line-height:1.5}"
              ".d-tight .box{padding:3mm 3.8mm 3.2mm}"
              ".d-tight .figs{padding:2.4mm 3.6mm 2.6mm}.d-tight .fig{margin-top:.8mm}"
              ".d-tight .honest{margin-top:2.6mm;padding-top:2mm}"
              ".d-tight .body{padding-bottom:5.5mm}"
              ".d-tight .L-align .rows>.card,.d-tight .L-time .rows>.card{padding:1.9mm 0 2.1mm}"
              ".d-tight .ent{padding:2.4mm 0}.d-tight .el-g{padding:1.4mm 0}"),
    "roomy": (".d-roomy .pts li{font-size:9.4pt;line-height:1.6;margin-top:1.4mm}"
              ".d-roomy .job{padding:4.2mm 0 4mm}"
              ".d-roomy .sec{margin-top:6.2mm}"
              ".d-roomy .card.narrow{padding:3.8mm 4.4mm 3.6mm}"
              ".d-roomy .stack>.card{margin-bottom:4.4mm}"
              ".d-roomy .grid2{gap:4mm}.d-roomy .duo,.d-roomy .trio{margin-top:4.2mm;gap:4mm}"
              ".d-roomy .grp{margin-bottom:3.4mm}"
              ".d-roomy .edu-i{padding:2.8mm 0}"
              ".d-roomy .lead,.d-roomy .leadbox{font-size:9.8pt;line-height:1.68}"
              ".d-roomy .box{padding:4mm 4.6mm 4.2mm}"
              ".d-roomy .body{padding-bottom:9mm}"
              ".d-roomy .L-align .rows>.card,.d-roomy .L-time .rows>.card{padding:3.8mm 0 3.6mm}"
              ".d-roomy .ent{padding:4.2mm 0}.d-roomy .el-g{padding:2.4mm 0}"),
}

SHELL = ("<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"UTF-8\">\n"
         "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
         "<title>__TITLE__</title>\n<style>__FONTS____VARS____CSS__</style>\n</head>\n"
         "<body id=\"flat\">\n__BODY__\n__MEASURE__\n</body>\n</html>\n")


def build_html(c, t, title=None, density="std", measure=True, pages=None):
    """density：std / tight / roomy，或按页给的元组 ("tight", "roomy")；measure=False 时剥离量尺脚本（交付干净版）。
    pages：1（单页版）或 2（两页版）；不传时读 c.get('pages', 2)。"""
    th = resolve(t)
    th["_c"] = c
    n_pages = int(pages if pages is not None else c.get("pages", 2))
    body = "".join(one_page(c, th) if n_pages == 1 else PAGES[th["layout"]](c, th))
    ds = tuple(density) if isinstance(density, (tuple, list)) else (density,)
    if ds != ("std",):
        parts = body.split('<section class="page ')
        body = parts[0] + "".join('<section class="page d-%s ' % (ds[i] if i < len(ds) else ds[-1]) + p
                                  for i, p in enumerate(parts[1:]))
    one_css = ".solo{display:grid;grid-template-columns:1fr;margin-top:3.2mm}.one-pg .sec{margin-top:3.8mm;margin-bottom:2mm}.one-pg .job{padding-top:2.2mm;padding-bottom:2.2mm}"
    extra = one_css + "".join(DENSITY_CSS[d] for d in ("tight", "roomy") if d in ds)
    doc = (SHELL.replace("__TITLE__", E(title or "%s · %s · %s" % (c["name"], c.get("title", ""), t["name"])))
           .replace("__FONTS__", fonts_css(th))
           .replace("__VARS__", vars_css(th))
           .replace("__CSS__", CSS + extra)
           .replace("__BODY__", body)
           .replace("__MEASURE__", MEASURE if measure else ""))
    return doc, th
