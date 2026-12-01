# -*- coding: utf-8 -*-
"""渲染与量尺：把简历 HTML 截成逐页 PNG、导出 PDF，并量每页每一栏的填充率与是否溢出。

用法：
  python shoot.py <html> <输出前缀> [--pages 2] [--scale 2]
量尺结果靠页面里那段只读脚本写进 data-fill / data-over 属性，这里用 --dump-dom 读回来。
"""
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PX_W, PX_H = 794, 1123  # A4 @ 96dpi
BASE_FLAGS = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run"]


def _url(path):
    """只接受真实存在的 .html 文件，转成带 #flat 锚点的本地网址（as_uri 负责转义）。"""
    real = Path(os.path.realpath(path))
    if not real.is_file() or real.suffix.lower() != ".html":
        raise ValueError("not an html file: %s" % path)
    return real.as_uri() + "#flat"


def _base(profile):
    """无头 Chrome 的固定参数。并发时每个线程必须给自己的 profile，否则互相抢锁静默失败。"""
    return [CHROME] + BASE_FLAGS + (["--user-data-dir=" + profile] if profile else [])


def measure(path, pages=2, profile=None):
    """返回 [([每栏填充率%], 是否溢出), ...每页]。"""
    url = _url(path)
    r = subprocess.run(
        _base(profile) + ["--window-size=%d,%d" % (PX_W, PX_H * pages), "--virtual-time-budget=3000",
                          "--dump-dom", url],
        capture_output=True, timeout=240, shell=False, check=False)
    dom = r.stdout.decode("utf-8", "replace")
    out = []
    for pg in re.split(r'<section class="page', dom)[1:]:
        cols = [float(x) for x in re.findall(r'data-fill="([\d.]+)"', pg)]
        out.append((cols, 'data-over="1"' in pg))
    return out


def shoot_images(path, pages=2, scale=2, profile=None):
    """整篇截一张长图再按页裁开，返回每页的 PIL 图像。"""
    url = _url(path)
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        subprocess.run(
            _base(profile) + ["--force-device-scale-factor=%d" % scale,
                              "--window-size=%d,%d" % (PX_W, PX_H * pages),
                              "--virtual-time-budget=5000", "--screenshot=" + tmp, url],
            capture_output=True, timeout=240, shell=False, check=False)
        im = Image.open(tmp).convert("RGB")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return [im.crop((0, int(round(i * PX_H * scale)), im.width, int(round((i + 1) * PX_H * scale))))
            for i in range(pages)]


def shoot(path, prefix, pages=2, scale=2, profile=None):
    """截逐页图落盘，返回每页 PNG 路径。"""
    outs = []
    for i, im in enumerate(shoot_images(path, pages, scale, profile)):
        dst = "%s-p%d.png" % (prefix, i + 1)
        im.save(dst)
        outs.append(dst)
    return outs


def render_set(jobs, workers=4):
    """并发渲染一批页面。jobs 是 [(html 路径, 输出前缀), ...]，返回 {输出前缀: [每页 PNG 路径]}。"""
    seq = itertools.count()

    def one(job):
        path, prefix = job
        prof = os.path.join(tempfile.gettempdir(), "resume-sop-chrome-%d" % next(seq))
        try:
            return prefix, shoot(path, prefix, 2, 2, prof)
        finally:
            shutil.rmtree(prof, ignore_errors=True)

    with ThreadPoolExecutor(max(1, workers)) as ex:
        return dict(ex.map(one, jobs))


def to_pdf(html_path, pdf_path, profile=None):
    url = _url(html_path)
    subprocess.run(
        _base(profile) + ["--no-pdf-header-footer", "--virtual-time-budget=8000",
                          "--print-to-pdf=" + Path(os.path.realpath(pdf_path)).as_posix(), url],
        capture_output=True, timeout=240, shell=False, check=False)
    return os.path.isfile(pdf_path) and os.path.getsize(pdf_path) > 10000


def sheet(paths, dst, cols=3, tile_w=560):
    """把若干页图拼成一张验收墙（只缩放，不加标注）。"""
    ims = [Image.open(p) for p in paths]
    th = int(round(tile_w * PX_H / float(PX_W)))
    rows = (len(ims) + cols - 1) // cols
    pad = 8
    out = Image.new("RGB", (cols * tile_w + (cols + 1) * pad, rows * th + (rows + 1) * pad), "#6d6d6d")
    for i, im in enumerate(ims):
        x = pad + (i % cols) * (tile_w + pad)
        y = pad + (i // cols) * (th + pad)
        out.paste(im.resize((tile_w, th), Image.LANCZOS), (x, y))
    out.save(dst)
    return dst, out.size


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    n_pages = int(args[args.index("--pages") + 1]) if "--pages" in args else 2
    n_scale = int(args[args.index("--scale") + 1]) if "--scale" in args else 2
    print(measure(args[0], n_pages))
    print(shoot(args[0], args[1], n_pages, n_scale))
