# -*- coding: utf-8 -*-
"""抓取西文字体（仅拉丁子集 woff2）→ assets/fonts/

简历正文是中文，用本机思源黑体/宋体；西文与数字用这里的小字体文件，
主题引擎构建时把它们以 base64 内嵌进 HTML，成品单文件可打印、不依赖网络。

用法：python fetch_fonts.py            # 抓 FONTS 里列出的全部
来源：Google Fonts（均为 OFL/Apache 开源授权）。需要 curl（走系统代理）。
"""
import io
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "fonts")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
# 字体名 → 需要的字重
FONTS = {
    "JetBrains Mono": [400, 700],
    "Space Mono": [400, 700],
    "DM Mono": [400, 500],
    "IBM Plex Mono": [400, 600],
    "Outfit": [500, 800],
    "Nunito": [600, 800],
    "Playfair Display": [600, 800],
    "Instrument Sans": [400, 500],
}
BLOCK = re.compile(r"/\* (\w[\w-]*) \*/\s*@font-face \{(.*?)\}", re.S)


def css_for(family, weights):
    q = "family=%s:wght@%s&display=swap" % (family.replace(" ", "+"), ";".join(str(w) for w in weights))
    r = subprocess.run(["curl", "-s", "-m", "20", "-A", UA,
                        "https://fonts.googleapis.com/css2?" + q], capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def main():
    os.makedirs(OUT, exist_ok=True)
    for family, weights in FONTS.items():
        css = css_for(family, weights)
        for m in BLOCK.finditer(css):
            if m.group(1) != "latin":
                continue
            body = m.group(2)
            url = re.search(r"url\((https://[^)]+\.woff2)\)", body)
            w = re.search(r"font-weight:\s*(\d+)", body)
            if not url or not w:
                continue
            slug = family.lower().replace(" ", "-") + "-" + w.group(1) + ".woff2"
            dst = os.path.join(OUT, slug)
            subprocess.run(["curl", "-s", "-m", "30", "-o", dst, url.group(1)], check=False)
            print(slug, os.path.getsize(dst) if os.path.exists(dst) else 0, "bytes")


if __name__ == "__main__":
    main()
