# -*- coding: utf-8 -*-
"""抓取并清洗图标 → assets/icons.json

品牌图标取自 cdn.simpleicons.org（自带品牌色，CC0），线性图标取自 lucide-static（ISC）。
下载件按不可信数据处理：只保留白名单内的几何属性，其余（脚本、事件、外链）一律丢弃，
生成物里只有 path/circle/rect/line/polyline 的坐标数据。

用法：python fetch_icons.py brand python pandas github
      python fetch_icons.py ui briefcase graduation-cap
不带参数 = 只重新清洗临时目录里已有的文件。
需要 curl（走系统代理）；临时目录用完即删。
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "icons.json")
LUCIDE_VER = "0.469.0"
ALLOW = {"d", "cx", "cy", "r", "x", "y", "x1", "x2", "y1", "y2",
         "width", "height", "rx", "ry", "points"}
BAD = re.compile(r"[<>\"\\]")
TAG = re.compile(r"<(path|circle|rect|line|polyline|polygon|ellipse)\b([^>]*?)/?>", re.S)
ATTR = re.compile(r"([a-zA-Z0-9:.-]+)=\"([^\"]*)\"")
FILL = re.compile(r"<svg[^>]*fill=\"(#[0-9A-Fa-f]{6})\"")


def shapes(svg):
    out = []
    for m in TAG.finditer(svg):
        attrs = {}
        for a in ATTR.finditer(m.group(2)):
            k, v = a.group(1), a.group(2)
            if k in ALLOW and not BAD.search(v) and len(v) < 8000:
                attrs[k] = v
        if attrs:
            out.append([m.group(1), attrs])
    return out


def load():
    if os.path.exists(OUT):
        return json.load(io.open(OUT, encoding="utf-8"))
    return {"brand": {}, "ui": {}}


def fetch(kind, names, lib):
    tmp = tempfile.mkdtemp(prefix="rs-icons-")
    try:
        for n in names:
            # 品牌服务不带后缀；线性图标服务要带 .svg
            url = ("https://cdn.simpleicons.org/" + n if kind == "brand" else
                   "https://unpkg.com/lucide-static@%s/icons/" % LUCIDE_VER + n + ".svg")
            f = os.path.join(tmp, "%s_%s.svg" % (kind, n))
            subprocess.run(["curl", "-s", "-m", "15", "-o", f, url], check=False)
            if not os.path.exists(f) or os.path.getsize(f) == 0:
                print("missing:", kind, n)
                continue
            svg = io.open(f, encoding="utf-8", errors="replace").read()
            sh = shapes(svg)
            if not sh:
                print("no geometry:", kind, n)
                continue
            if kind == "brand":
                hx = FILL.search(svg)
                if not hx:
                    print("no brand colour:", n)
                    continue
                lib["brand"][n] = {"hex": hx.group(1).upper(), "shapes": sh}
            else:
                lib["ui"][n] = {"shapes": sh}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    lib = load()
    if len(argv) >= 2 and argv[0] in ("brand", "ui"):
        fetch(argv[0], argv[1:], lib)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(lib, ensure_ascii=False, separators=(",", ":")))
    print("brand", len(lib["brand"]), "| ui", len(lib["ui"]), "->", os.path.normpath(OUT))


if __name__ == "__main__":
    main(sys.argv[1:])
