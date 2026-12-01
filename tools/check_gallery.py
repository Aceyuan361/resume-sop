# -*- coding: utf-8 -*-
"""主题册自检：在几个宽度下截首屏，并把主要交互状态各截一张，供人眼（或多模态 agent）过目。

用法：python check_gallery.py [主题册.html] [--out test/gallery]
产出：输出目录里的 w<宽度>.png（首屏）、state-<状态>.png，以及 states.txt（每个状态下读回来的事实）。
遮挡、拥挤、按钮换行难看这类问题量尺抓不到，只能看这些图；states.txt 用来核对逻辑（筛出几套、有没有横向滚动）。
"""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shoot  # noqa: E402

ROOT = Path(os.path.normpath(os.path.join(HERE, ".."))).resolve()
WIDTHS = [(1440, 900), (1024, 768), (768, 1024), (390, 844), (320, 700)]
STATES = [  # 名称 → 页面脚本跑完后要执行的动作
    ("panel", "document.getElementById('filterBtn').click();"),
    ("filter", "document.querySelector('.chips[data-axis=\"scene\"] .chip[data-val=\"grad\"]').click();"
               "document.getElementById('filterBtn').click();"),
    ("pin", "['mitao', 'tiankong', 'xiangrikui'].forEach(function (k) {"
            "document.querySelector('.tcard[data-key=\"' + k + '\"] .pin').click(); });"
            "document.getElementById('pinnedBtn').click();"),
    ("lightbox", "document.querySelector('.tcard[data-key=\"zhusha\"] .tcard__pic').click();"),
]
READ = ("(function(){function q(s){var e=document.querySelector(s);return e?e.textContent:'';}"
        "var d=document.documentElement;"
        "var r={visible:window.__resumeThemes?window.__resumeThemes.visible():null,status:q('#status'),"
        "filter:q('#filterBtn'),pinned:q('#pinnedBtn'),pinnedDisabled:document.getElementById('pinnedBtn').disabled,"
        "emptyHidden:document.getElementById('empty').hidden,lbHidden:document.getElementById('lb').hidden,"
        "lbName:q('.lb__name'),where:q('.lb__where'),chipsDisabled:document.querySelectorAll('.chip:disabled').length,"
        "noticeHidden:document.getElementById('notice').hidden,notice:q('#notice'),"
        "cards:document.querySelectorAll('.tcard').length,shown:document.querySelectorAll('.tcard:not([hidden])').length,"
        "imgsLoaded:document.querySelectorAll('#grid img[src]').length,"
        "sideways:d.scrollWidth>d.clientWidth,scrollW:d.scrollWidth,clientW:d.clientWidth,"
        "pick:window.__resumeThemes?window.__resumeThemes.pickText({name:'深空蓝',key:'shenkong'}):null};"
        "var pre=document.createElement('pre');pre.id='__check';pre.textContent=JSON.stringify(r);"
        "pre.style.display='none';document.body.appendChild(pre);})();"
        "function warm(){Array.prototype.forEach.call(document.images,function(i){if(!i.src)return;"
        "try{var cv=document.createElement('canvas');cv.width=cv.height=1;cv.getContext('2d').drawImage(i,0,0,1,1);}catch(e){}});}"
        "if(document.readyState==='complete')warm();else window.addEventListener('load',warm);})();")


WRAP = ("<!DOCTYPE html><html><body style=\"margin:0;background:#9a9a9a\">"
        "<iframe id=\"f\" src=\"inner.html\" style=\"display:block;width:%dpx;height:%dpx;border:0\"></iframe>"
        "<script>window.addEventListener('load',function(){setTimeout(function(){"
        "var d=document.getElementById('f').contentDocument,p=d&&d.getElementById('__check');"
        "if(p){var c=d.createElement('pre');c.id='__check';c.style.display='none';c.textContent=p.textContent;"
        "document.body.appendChild(c);}},400);});</script></body></html>")


def run(html, action, width, height, shot_path=None):
    """把动作脚本接在页面脚本后面跑一遍：返回读回来的事实字典，可选同时截图。
    无头 Chrome 的窗口最窄只有 500px 左右，窄屏改用同尺寸的内嵌框来模拟。"""
    src = io.open(html, encoding="utf-8").read()
    work = tempfile.mkdtemp(prefix="resume-check-")
    try:
        inner = os.path.join(work, "inner.html")
        # 自检时关掉过渡动画：无头浏览器截图不等动画走完，会把面板淡入到一半的样子拍下来
        io.open(inner, "w", encoding="utf-8").write(
            src.replace("</head>", "<style>*{transition:none!important;animation:none!important}</style></head>")
            .replace("</body>", "<script>(function(){" + action + READ + "</script></body>"))
        page = inner if width >= 500 else os.path.join(work, "wrap.html")
        if width < 500:
            io.open(page, "w", encoding="utf-8").write(WRAP % (width, height))
        url, shot = shoot._url(page), Path(shot_path).resolve().as_posix() if shot_path else None
        dom = subprocess.run(
            [shoot.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
             "--allow-file-access-from-files", "--window-size=%d,%d" % (width, height),
             "--virtual-time-budget=6000", "--dump-dom", url],
            capture_output=True, timeout=240, shell=False, check=False).stdout
        m = re.search(r'<pre id="__check"[^>]*>(.*?)</pre>', dom.decode("utf-8", "replace"), re.S)
        facts = json.loads(m.group(1)) if m else {"error": "没读到自检结果"}
        if shot:
            # run-all-compositor-stages-before-draw：等图片解码和合成走完再拍，否则刚显示出来的卡片会是空白
            subprocess.run(
                [shoot.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                 "--allow-file-access-from-files", "--run-all-compositor-stages-before-draw",
                 "--window-size=%d,%d" % (width, height),
                 "--virtual-time-budget=8000", "--screenshot=" + shot, url],
                capture_output=True, timeout=240, shell=False, check=False)
        return facts
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="?", default=str(ROOT / "references" / "gallery.html"))
    ap.add_argument("--out", default=str(ROOT / "test" / "gallery"))
    a = ap.parse_args()
    html = Path(a.html).resolve()
    if not html.is_file():
        sys.exit("找不到主题册：%s" % html)
    os.makedirs(a.out, exist_ok=True)
    sys.stdout.reconfigure(encoding="utf-8")
    lines, bad = [], []
    for w, h in WIDTHS:
        f = run(str(html), "", w, h, os.path.join(a.out, "w%d.png" % w))
        lines.append("宽 %d：%s" % (w, json.dumps(f, ensure_ascii=False)))
        if f.get("sideways") or not f.get("cards"):
            bad.append("宽 %d 出现横向滚动或没有卡片" % w)
    for name, action in STATES:
        f = run(str(html), action, 1440, 900, os.path.join(a.out, "state-%s.png" % name))
        lines.append("状态 %s：%s" % (name, json.dumps(f, ensure_ascii=False)))
    # 候选模式靠网址带 #only=，直接开原文件读结果，不注入动作；候选取这份主题册里自己的前几套
    keys = re.findall(r'"key":"([\w-]+)"', io.open(str(html), encoding="utf-8").read())
    picks = keys[:4] if len(keys) > 4 else keys[:max(0, len(keys) - 1)]
    dom = "" if not picks else subprocess.run(
        [shoot.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         "--window-size=1440,900", "--virtual-time-budget=6000", "--dump-dom", html.as_uri() + "#only=" + ",".join(picks)],
        capture_output=True, timeout=240, shell=False, check=False).stdout.decode("utf-8", "replace")
    shown = len(re.findall(r'<article class="tcard" data-key="[\w-]+">', dom)) - len(re.findall(
        r'<article class="tcard" data-key="[\w-]+"[^>]*hidden', dom))
    notice = re.search(r'<p class="notice" id="notice"[^>]*>(.*?)</p>', dom, re.S)
    has_notice = bool(notice) and "收起来了" in notice.group(1) and "hidden" not in notice.group(0)[:60]
    lines.append("候选模式：亮出 %d 套（应为 %d），提示语%s" % (shown, len(picks), "出现" if has_notice else "没出现"))
    if shown != len(picks) or not has_notice:
        bad.append("候选模式不对")
    io.open(os.path.join(a.out, "states.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    for b in bad:
        print("!! " + b)
    print("截图在：%s" % a.out)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
