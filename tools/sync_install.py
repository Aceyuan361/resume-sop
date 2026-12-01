# -*- coding: utf-8 -*-
"""把这份 skill 镜像到已安装的技能目录：源码在项目目录里改，agent 加载的是安装目录那一份。

用法：python sync_install.py [--to <安装目录>] [--prune]
默认目标是用户目录下的 .zcode/skills/resume-sop；那个目录不存在就直接提示，不替用户新建。

- 复制的都是本项目里已经写好的文件（源码经 Write/Edit 提交、文档经人工过目），这里不做任何改写。
- 安装目录里有、源目录里没有的文件视为历史遗留：默认只列出来，加 --prune 才删。
- 目标目录必须带着 name: resume-sop 的 SKILL.md，防止指错目录把别的东西清掉。
"""
import argparse
import io
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, ".."))
FILES = ["SKILL.md", "README.md", ".gitignore"]  # 根目录文件
DIRS = {  # 相对路径 → 只复制哪些文件（空表示整目录）
    "tools": ("*.py", "*.html"),
    "assets": ("*.json", "*.png"),  # 图标库、调色板库、演示证件照
    "references": ("*.md", "*.html", "*.png"),
    "references/themes": ("*.html",),
    "references/pdf": ("*.pdf",),
    "test/shots": ("sheet-*.png",),
    "test/pdfshots": ("wall-*.png",),
    "test/gallery": ("*.png", "*.txt"),
}
TREES = ["assets/fonts"]  # 整棵复制
SKIP = ("__pycache__", ".mimosa", ".taste-skill")


def _ok(rel, names):
    return [n for n in names if n not in SKIP and not n.endswith(".pyc") and not n.endswith(".log")]


def collect(root):
    """列出 root 下这套 skill 该有的全部相对路径（文件）。"""
    out = set()
    for f in FILES:
        if os.path.isfile(os.path.join(root, f)):
            out.add(f)
    import glob
    for d, pats in DIRS.items():
        base = os.path.join(root, d)
        for pat in pats:
            for f in glob.glob(os.path.join(base, pat)):
                if os.path.isfile(f):
                    out.add(os.path.relpath(f, root).replace("\\", "/"))
    for t in TREES:
        for dp, dns, fns in os.walk(os.path.join(root, t)):
            dns[:] = _ok("", dns)
            for fn in fns:
                out.add(os.path.relpath(os.path.join(dp, fn), root).replace("\\", "/"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--to", dest="to", default=os.path.join(os.path.expanduser("~"), ".zcode", "skills", "resume-sop"))
    ap.add_argument("--prune", action="store_true", help="删掉安装目录里源目录已经没有的文件")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    dst = os.path.normpath(a.to)
    if not os.path.isdir(dst):
        sys.exit("安装目录不存在，不替你新建：%s" % dst)
    if os.path.normcase(dst) == os.path.normcase(SRC) or dst.startswith(SRC + os.sep) or SRC.startswith(dst + os.sep):
        sys.exit("安装目录和源目录是同一个（或互相包含），不用同步：%s" % dst)
    skill = io.open(os.path.join(dst, "SKILL.md"), encoding="utf-8", errors="replace").read()
    if not re.search(r"^name:\s*resume-sop\b", skill, re.M):
        sys.exit("目标目录不像这份 skill 的安装目录（SKILL.md 里没有 name: resume-sop）：%s" % dst)

    want = collect(SRC)
    # 安装目录里现存的所有文件（用来找历史遗留）
    present = set()
    for dp, dns, fns in os.walk(dst):
        rel_dp = os.path.relpath(dp, dst).replace("\\", "/")
        for fn in fns:
            present.add(fn if rel_dp == "." else rel_dp + "/" + fn)

    copied = 0
    for rel in sorted(want):
        s, d = os.path.join(SRC, rel.replace("/", os.sep)), os.path.join(dst, rel.replace("/", os.sep))
        if os.path.isfile(d) and os.path.getsize(d) == os.path.getsize(s) and int(os.path.getmtime(d)) >= int(os.path.getmtime(s)):
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)
        copied += 1

    stale = sorted(p for p in present - want if p.split("/")[0] in {"tools", "references", "assets", "test"}
                   or p in {"SKILL.md", "README.md", ".gitignore"})
    stale = [p for p in stale if "__pycache__" not in p and ".mimosa" not in p and not p.endswith(".pyc")]
    removed = []
    if a.prune:
        for rel in stale:
            p = os.path.join(dst, rel.replace("/", os.sep))
            if os.path.isfile(p):
                os.remove(p)
                removed.append(rel)
    for dp, dns, _ in os.walk(dst, topdown=False):
        for d in list(dns):
            full = os.path.join(dp, d)
            if d in ("__pycache__",):
                shutil.rmtree(full, ignore_errors=True)
        if not os.listdir(dp):
            os.rmdir(dp)
    print("安装目录：%s" % dst)
    print("复制或更新 %d 个文件，共 %d 个" % (copied, len(want)))
    if removed:
        print("已删除历史遗留 %d 个：%s" % (len(removed), "、".join(removed)))
    left = [p for p in stale if p not in removed]
    if left:
        print("安装目录里还有 %d 个这里没有的文件（加 --prune 才删）：%s" % (len(left), "、".join(left[:12])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
