# -*- coding: utf-8 -*-
"""汇总构建日志里的量尺结果：按构图分组，列出每页每栏填充率、标出溢出与半空。

用法：python -I measure_report.py <构建日志>
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_themes as bt  # noqa: E402

LINE = re.compile(r"^(\S+) \[\(\[([^\]]*)\], (True|False)\), \(\[([^\]]*)\], (True|False)\)\]", re.M)


def main(path):
    raw = open(path, "rb").read()
    try:
        log = raw.decode("utf-8")
    except UnicodeDecodeError:  # 控制台是 GBK 时落盘的日志
        log = raw.decode("gbk", "replace")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "Traceback" in log:
        print(log[-900:])
        return
    lay = {t["key"]: t["layout"] for t in bt.THEMES}
    nums = lambda s: [float(x) for x in s.split(",") if x.strip()]
    res = {}
    for k, a, oa, b, ob in LINE.findall(log):
        res[k] = (nums(a), oa == "True", nums(b), ob == "True")
    for code, name in bt.LAYOUT_NAMES.items():
        keys = [k for k in lay if lay[k] == code and k in res]
        if not keys:
            continue
        print("==", name)
        for k in keys:
            p1, o1, p2, o2 = res[k]
            flag = "".join("  << 第%d页溢出" % (i + 1) for i, o in enumerate((o1, o2)) if o)
            flag += "".join("  << 第%d页半空(%s)" % (i + 1, "/".join("%.0f" % x for x in p if x < 70))
                            for i, p in enumerate((p1, p2)) if min(p) < 70)
            print("  %-11s p1 %s | p2 %s%s" % (
                k, " ".join("%5.1f" % x for x in p1), " ".join("%5.1f" % x for x in p2), flag))
    for line in log.splitlines():
        if line.startswith("!!"):
            print(line)


if __name__ == "__main__":
    main(sys.argv[1])
