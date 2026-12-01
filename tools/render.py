# -*- coding: utf-8 -*-
"""把一份简历内容渲染成成品：选定主题 → HTML（可再出 PDF）+ 逐页截图 + 量尺报告。

用法：
  python render.py --content 我的简历.py --theme zhusha --out ./我的简历
      → 我的简历.html、我的简历-p1.png、我的简历-p2.png，并打印量尺报告
  加 --pdf 再出一份 我的简历.pdf
  加 --mix layout=time 或 --mix scheme=wine 可以混搭构图与配色（可以写多个）
  加 --no-photo 出无照片版；--photo 换一张证件照；--density std|tight|roomy 不让它自动选密度
报告里出现「放不下」就说明内容超出一页，要回头删内容，不是改主题能解决的。
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_themes as bt  # noqa: E402
import engine  # noqa: E402
import shoot  # noqa: E402

DENSITIES = ("std", "tight", "roomy")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content", help="简历数据文件（.py，里面有一个 C）。不给就用内置的演示人物")
    ap.add_argument("--theme", required=True, help="主题 key，见 references/theme-registry.md")
    ap.add_argument("--mix", action="append", default=[], metavar="项=值",
                    help="在这套主题上改一项，如 layout=time、scheme=wine、head=plain、photo=ph-circle")
    ap.add_argument("--out", default="简历", help="输出文件名前缀，默认「简历」")
    ap.add_argument("--pdf", action="store_true", help="同时导出 PDF")
    ap.add_argument("--no-photo", action="store_true", help="无照片版")
    ap.add_argument("--photo", help="换一张证件照（图片路径）")
    ap.add_argument("--pages", default="auto", choices=("auto", "1", "2"), help="页数：1（单页版）/ 2（两页版）/ auto（读内容里的 pages，默认 2）")
    ap.add_argument("--density", default="auto", choices=("auto",) + DENSITIES, help="密度档，默认自动")
    a = ap.parse_args()

    base = next((t for t in bt.THEMES if t["key"] == a.theme), None)
    if not base:
        sys.exit("没有这个主题：%s（可选：%s）" % (a.theme, "、".join(t["key"] for t in bt.THEMES)))
    t = dict(base)
    for kv in a.mix:
        k, sep, v = kv.partition("=")
        if not sep or not v:
            sys.exit("--mix 要写成 项=值，收到的是：%s" % kv)
        t[k] = v
    c = engine.load_content(a.content)
    if a.no_photo:
        c["photo"] = None
    if a.photo:
        c["photo"] = a.photo
    n_pages = int(c.get("pages", 2)) if a.pages == "auto" else int(a.pages)

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    html_path = out + ".html"
    fixed = (a.density,) * n_pages if a.density != "auto" else None
    try:
        doc, th, ds, fills = bt.fit(c, t, html_path, clean=True, fixed=fixed, pages=n_pages)
    except (KeyError, AssertionError) as e:
        sys.exit("主题配方不成立：%s" % e)
    pngs = shoot.shoot(html_path, out, n_pages, 2)
    pdf = None
    if a.pdf:
        pdf = out + ".pdf"
        if not shoot.to_pdf(html_path, pdf):
            sys.exit("PDF 没导出来：%s" % pdf)

    over = any(o for _cols, o in fills)
    print("主题：%s（%s）%s" % (t["name"], t["key"], ("，混搭：" + "，".join(a.mix)) if a.mix else ""))
    print("密度：%s" % bt.density_label(ds))
    for i, (cols, o) in enumerate(fills):
        print("第%d页：%s%s" % (i + 1, " / ".join("填充率 %.0f%%" % x for x in cols) or "无量尺数据",
                                "  ← 放不下，要删内容" if o else ""))
    print("成品：%s" % html_path)
    print("截图：%s" % "、".join(pngs))
    if pdf:
        print("PDF：%s" % pdf)
    print("下一步：必须真的打开截图看一遍（对齐、留白、重叠、照片），没问题再交付。")
    return 1 if over else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
