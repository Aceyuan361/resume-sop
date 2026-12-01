# -*- coding: utf-8 -*-
"""把 26 套主题 HTML 导出成 PDF，并栅格化拼墙核对。

用法：
  python -I export_pdfs.py            # 全量导出 + 栅格化拼墙
  python -I export_pdfs.py shenkong   # 只导指定主题
产出：
  references/pdf/t-<key>.pdf          # 每套一份 PDF（A4 两页）
  test/pdfshots/<key>-f<页>.png       # PDF 栅格化帧
  test/pdfshots/wall-<批次>.png       # 核对墙
"""
import io
import os
import subprocess
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_themes as bt  # noqa: E402
import shoot  # noqa: E402

ROOT = bt.ROOT
PDF_DIR = os.path.join(ROOT, "references", "pdf")
FRAME_DIR = os.path.join(ROOT, "test", "pdfshots")

FLAGS = ["--no-pdf-header-footer", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         "--virtual-time-budget=8000"]


def to_pdf(html_path, pdf_path):
    url = shoot._url(html_path)
    r = subprocess.run([shoot.CHROME, "--headless=new"] + FLAGS +
                       ["--print-to-pdf=" + pdf_path.replace("\\", "/"), url],
                       capture_output=True, timeout=240, shell=False)
    return os.path.isfile(pdf_path) and os.path.getsize(pdf_path) > 10000


def raster(pdf_path, prefix, dpi=60):
    doc = pymupdf.open(pdf_path)
    outs = []
    for i, page in enumerate(doc):
        dst = "%s-f%d.png" % (prefix, i + 1)
        page.get_pixmap(dpi=dpi).save(dst)
        outs.append(dst)
    n = len(doc)
    doc.close()
    return outs, n


def main(keys=None):
    os.makedirs(PDF_DIR, exist_ok=True)
    os.makedirs(FRAME_DIR, exist_ok=True)
    frames = []
    for t in bt.THEMES:
        if keys and t["key"] not in keys:
            continue
        html = os.path.join(bt.OUT, "t-%s.html" % t["key"])
        pdf = os.path.join(PDF_DIR, "t-%s.pdf" % t["key"])
        ok = to_pdf(html, pdf)
        if not ok:
            print("!! %s PDF 导出失败" % t["key"])
            continue
        fs, n = raster(pdf, os.path.join(FRAME_DIR, t["key"]))
        tag = "ok" if n == 2 else "!! %d 页" % n
        frames += fs
        print("%-11s %s  %5.0f KB" % (t["key"], tag, os.path.getsize(pdf) / 1024.0))
    for i in range(0, len(frames), 12):
        dst = os.path.join(FRAME_DIR, "wall-%d.png" % (i // 12 + 1))
        print(shoot.sheet(frames[i:i + 12], dst, 4, 400), )


if __name__ == "__main__":
    main(set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None)
