# -*- coding: utf-8 -*-
"""高度探针：看指定页的栏里每块内容各占多高，找溢出去向。

用法：python -I probe_heights.py <html> <页号1/2>
原理：往页面里注入只读脚本，把该页每个直接子块的 class 和 offsetHeight 写进 data-h，
再用 Chrome --dump-dom 读回来。只读不改，不落盘。
"""
import io
import os
import re
import subprocess
import sys
import tempfile

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PX_W, PX_H = 794, 1123

PROBE = (
    "<script>(function(){var pages=document.querySelectorAll('.page');var p=pages[%d];"
    "function walk(el,depth,path){var kids=el.children;for(var i=0;i<kids.length;i++){var k=kids[i];"
    "var r=k.getBoundingClientRect();var tag=k.tagName.toLowerCase()+'.'+(k.className||'').toString().split(' ')[0];"
    "k.setAttribute('data-h',path+'/'+tag+' '+Math.round(r.height)+'px');"
    "if(depth>0)walk(k,depth-1,path+i);}}"
    "walk(p,2,'');})();</script>"
)


def main(path, page_no):
    html = open(path, encoding="utf-8").read()
    probe = PROBE % (page_no - 1)
    html = html.replace("</body>", probe + "</body>")
    fd, tmp = tempfile.mkstemp(suffix=".html")
    os.close(fd)
    io.open(tmp, "w", encoding="utf-8").write(html)
    url = "file:///" + os.path.realpath(tmp).replace("\\", "/") + "#flat"
    r = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         "--window-size=%d,%d" % (PX_W, PX_H * 2), "--virtual-time-budget=3000",
         "--dump-dom", url], capture_output=True, timeout=180, shell=False)
    os.remove(tmp)
    dom = r.stdout.decode("utf-8", "replace")
    pg = re.split(r'<section class="page', dom)[page_no]
    for h, cls in re.findall(r'data-h="([^"]+)" data-h="[^"]*"', pg):
        print(h)
    # data-h 可能与 data-fill 同属性顺序不同，做稳妥解析
    for m in re.finditer(r'<(\w+)[^>]*?class="([^"]*)"[^>]*?data-h="([^"]*)"', pg):
        print("%-58s %s" % (m.group(3), m.group(2)[:44]))
    for m in re.finditer(r'<(\w+)[^>]*?data-h="([^"]*)"[^>]*?class="([^"]*)"', pg):
        print("%-58s %s" % (m.group(2), m.group(3)[:44]))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)
