# -*- coding: utf-8 -*-
"""主题册：把主题库排成一张可以挑的网页（单文件 HTML，内嵌每套的两页预览图）。

用法：
  python build_gallery.py                      # 样册：演示人物的简历 × 全部主题 → references/gallery.html
  python build_gallery.py --reuse              # 同上，直接用 references/themes/ 里已排好的成品，不再重排
  python build_gallery.py --content 我的简历.py --only zhusha,daiqing,zhuqing --out 试衣间.html --open
                                               # 试衣间：用求职者自己的简历排几套候选，做好后直接在浏览器打开

样册网址后面带 #only=zhusha,daiqing 打开时，先只亮出这几套，其余收起来。
"""
import argparse
import base64
import html
import io
import json
import os
import shutil
import sys
import tempfile
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_themes as bt  # noqa: E402
import engine  # noqa: E402
import shoot  # noqa: E402

ROOT = engine.ROOT
PAGE = io.open(os.path.join(HERE, "gallery_page.html"), encoding="utf-8").read()
WIDTH, QUALITY, WORKERS = 860, 72, 4  # 预览图宽度（px）、WebP 质量、并发数


def _face(family, fn, weight):
    with open(os.path.join(ROOT, "assets", "fonts", fn), "rb") as fh:
        return ("@font-face{font-family:'%s';font-style:normal;font-weight:%s;"
                "src:url(data:font/woff2;base64,%s) format('woff2')}" % (
                    family, weight, base64.b64encode(fh.read()).decode("ascii")))


def webp(png):
    im = Image.open(png).convert("RGB")
    im = im.resize((WIDTH, int(round(WIDTH * im.height / im.width))), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WebP", quality=QUALITY, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def js(obj):
    """嵌进 <script> 的 JSON：压缩空白，并防止内容里出现 </script> 提前把脚本截断。"""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def build(content=None, keys=None, out=None, reuse=False, no_photo=False, note=None, open_it=False, pages=None):
    c = engine.load_content(content)
    if no_photo:
        c["photo"] = None
    n_pages = int(c.get("pages", 2)) if pages in (None, "auto") else int(pages)
    known = [t["key"] for t in bt.THEMES]
    unknown = [k for k in (keys or []) if k not in known]
    if unknown:
        raise SystemExit("没有这些主题：%s（可选：%s）" % ("、".join(unknown), "、".join(known)))
    themes = [t for t in bt.THEMES if not keys or t["key"] in keys]
    tmp = tempfile.mkdtemp(prefix="resume-gallery-")
    overs = []

    def fit_one(item):
        i, t = item
        prof = os.path.join(tempfile.gettempdir(), "resume-sop-fit-%d" % i)
        path = os.path.join(bt.OUT, "t-%s.html" % t["key"])
        try:
            if not (reuse and os.path.isfile(path)):
                path = os.path.join(tmp, t["key"] + ".html")
                _doc, _th, _ds, fills = bt.fit(c, t, path, clean=True, profile=prof, pages=n_pages)
                overs.extend("%s 第%d页放不下" % (t["key"], n + 1) for n, (_cols, over) in enumerate(fills) if over)
            return path
        finally:
            shutil.rmtree(prof, ignore_errors=True)

    try:
        with ThreadPoolExecutor(WORKERS) as ex:
            paths = list(ex.map(fit_one, enumerate(themes)))
        shots = shoot.render_set([(p, os.path.join(tmp, "shot-" + t["key"]), n_pages) for p, t in zip(paths, themes)], WORKERS, pages=n_pages)
        rows = []
        for t, path in zip(themes, paths):
            pngs = shots[os.path.join(tmp, "shot-" + t["key"])]
            p1 = pngs[0]
            p2 = pngs[1] if len(pngs) > 1 else None
            rows.append({"key": t["key"], "name": t["name"], "look": t["look"], "layout": t["layout"],
                         "who": t["who"], "scenes": list(t["scenes"]), "p1": webp(p1), "p2": webp(p2) if p2 else ""})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    n = len(rows)
    pick = "看中哪套，点「复制选型」，把那行字粘贴给 AI。"
    if content:
        lead = ["这 %d 套都用你的简历排好了版，文件只在你自己的电脑上。" % n, pick]
        footer = "这份预览只保存在你自己的电脑上，没有上传到任何地方。"
        title = "你的简历：%d 套候选主题" % n
    else:
        lead = ["%d 套主题，每套都用同一份简历排好了版。看中哪套，" % n,
                "点「复制选型」，把那行字粘贴给 AI。"]
        footer = "演示简历里的人物、公司、学校和数字均为虚构，证件照由 AI 生成。"
        title = "简历主题册：%d 套简历主题，挑一套做成你的简历" % n
    if note:
        lead = [note] + lead
    copy = {"h1": "简历主题册", "lead": lead, "footer": footer, "count": "%d 套" % n, "person": c["name"]}
    desc = "按人群、风格、构图筛选 %d 套简历主题，每套都有排好的两页预览，选中后复制名字交给 AI。" % n
    fonts = _face("Instrument Sans", "instrument-sans-400.woff2", "400 500") + _face("DM Mono", "dm-mono-400.woff2", "400")
    vocab = {"scenes": bt.SCENES, "looks": bt.LOOKS, "layouts": bt.LAYOUT_NAMES}
    doc = (PAGE.replace("__TITLE__", html.escape(title, quote=True))
           .replace("__DESC__", html.escape(desc, quote=True))
           .replace("__FONTS__", fonts)
           .replace("__PIN__", engine.icon("star"))
           .replace("__DATA__", js(rows))
           .replace("__VOCAB__", js(vocab))
           .replace("__COPY__", js(copy)))
    out = os.path.abspath(out or os.path.join(ROOT, "references", "gallery.html"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8").write(doc)
    print("主题册：%d 套，%.1f MB → %s" % (n, len(doc.encode("utf-8")) / 1048576.0, out))
    for w in overs:
        print("!! " + w)
    if open_it:
        webbrowser.open(Path(out).as_uri())
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content", help="简历数据文件（.py，里面有一个 C）。不给就用内置的演示人物")
    ap.add_argument("--only", help="只放这几套主题，逗号分隔的 key")
    ap.add_argument("--out", help="输出的 HTML 路径，默认 references/gallery.html")
    ap.add_argument("--reuse", action="store_true", help="直接用已排好的成品主题文件，不再重排")
    ap.add_argument("--no-photo", action="store_true", help="无照片版")
    ap.add_argument("--pages", default="auto", choices=("auto", "1", "2"), help="页数：1 / 2 / auto")
    ap.add_argument("--note", help="写在预览最前面的一句话，比如按什么挑的这几套")
    ap.add_argument("--open", action="store_true", help="做好后直接用默认浏览器打开")
    a = ap.parse_args()
    build(a.content, a.only.split(",") if a.only else None, a.out, a.reuse, a.no_photo, a.note, a.open, a.pages)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
