# -*- coding: utf-8 -*-
"""主题库 v4.3：内容数据 × 主题配方 → 每套一个单文件 HTML + 选型表。

用法：
  python build_themes.py                          # 全量构建（自动量尺选密度，不截图）
  python build_themes.py --only shenkong          # 只构建指定主题
  python build_themes.py --only shenkong --shoot  # 构建并逐页截图到 test/shots/
  python build_themes.py --clean                  # 交付版：成品里不留量尺脚本
  python build_themes.py --sheet p1               # 用已有截图拼验收墙

分类是三根互相独立的轴，写在每套主题的配方里：
  人群 scenes  求职的人是谁（可多选）——选主题先看这一轴
  风格 look    看起来的气质
  构图 layout  名字、照片、正文怎么摆
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine  # noqa: E402
import shoot  # noqa: E402
from content_demo import C  # noqa: E402

ROOT = engine.ROOT
OUT = os.path.join(ROOT, "references", "themes")
SHOTS = os.path.join(ROOT, "test", "shots")

SCENES = {  # 人群：求职的人是谁
    "tech": "互联网·技术", "design": "产品·设计·创意", "fin": "金融·法律·财务", "biz": "管理·咨询",
    "med": "医疗·健康", "edu": "教育·科研·留学", "gov": "公务员·国企·事业编", "mkt": "运营·新媒体·电商",
    "office": "文职·行政·HR", "trade": "工程·制造·实业", "service": "餐饮·酒店·零售·服务",
    "grad": "应届·实习", "any": "通用",
}
LOOKS = {  # 风格：看起来的气质
    "plain": "简约", "business": "商务稳重", "tech": "科技", "soft": "温柔暖调", "lively": "活泼可爱",
    "cn": "中式", "vivid": "明快撞色", "academy": "学术严谨", "formal": "公文庄重",
    "industrial": "工业硬朗", "editorial": "杂志编辑",
}
LAYOUT_NAMES = {"banner": "横幅", "side": "侧栏", "card": "名片", "center": "居中", "block": "色块名",
                "time": "时间轴", "vert": "竖排", "stick": "贴纸", "align": "左齐抬头", "edit": "杂志"}


def T(key, name, look, who, scheme, layout, scenes, **kw):
    assert look in LOOKS and layout in LAYOUT_NAMES and scheme in engine.SCHEMES, key
    assert all(s in SCENES for s in scenes), key
    d = dict(key=key, name=name, look=look, who=who, scheme=scheme, layout=layout, scenes=tuple(scenes))
    d.update(kw)
    return d


THEMES = [
    # —— 科技 ——
    T("shenkong", "深空蓝", "tech", "程序员 / AI / 数据", "abyss", "banner", ("tech",),
      decor=("mesh", "grid"), photo="ph-hex", card="white", chip="pill", head="underline", bullet="ring",
      radius="sharp", latin="jb", icons={"projects": "cpu"}),
    T("qingyu", "青屿", "tech", "产品 / 设计 / 互联网", "lagoon", "card", ("tech", "design"),
      decor=("dots",), photo="ph-squircle", ring="ring", card="outline", chip="outline", head="bar",
      bullet="dash", latin="outfit", icons={"projects": "zap"}),
    T("jiguang", "极光绿", "tech", "数据分析 / 运维 / 自动化", "aurora", "time", ("tech", "trade"),
      decor=("grid",), photo="ph-rounded", ring="ring-pri", card="tint", chip="pill", head="num",
      bullet="check", latin="dm"),
    # —— 简约 ——
    T("shuwei", "鼠尾草", "plain", "文职 / 通用", "sage", "center", ("office", "any", "grad"),
      photo="ph-circle", card="outline", chip="outline", head="center", bullet="dot", latin="outfit"),
    T("wulan", "雾蓝", "plain", "文职 / 行政 / 编辑", "mist", "banner", ("office", "any"),
      decor=("soft", "wave"), photo="ph-arch", ring="ring", card="tint", chip="pill", head="underline",
      bullet="dot", latin="outfit"),
    T("nuanxing", "暖杏", "soft", "运营 / 客服 / 温暖向", "apricot", "card", ("office", "service", "mkt", "grad"),
      decor=("blob",), photo="ph-squircle", ring="ring off", card="shadow", chip="pill", head="bar",
      bullet="ring", latin="nunito"),
    # —— 商务 ——
    T("zangqin", "藏青金", "business", "金融 / 咨询 / 国企 / 高管", "navy", "banner", ("fin", "biz", "gov"),
      decor=("clean",), photo="ph-rounded", ring="ring-acc", card="white", chip="outline", head="bar",
      bullet="dash", radius="sharp", head_serif=True, latin="playfair"),
    T("molv", "墨绿", "business", "咨询 / 法务 / 国企 / 稳重型", "forest", "block", ("biz", "fin", "gov"),
      decor=("clean",), photo="ph-circle", ring="ring-pri", card="tint", chip="outline", head="underline",
      bullet="dot", head_serif=True, latin="playfair"),
    T("jiuhong", "酒红", "business", "管理 / 品牌", "wine", "center", ("biz", "mkt"),
      decor=("paper",), photo="ph-circle", card="white", chip="outline", head="center", bullet="dash",
      cn="serif", latin="playfair"),
    # —— 古风 ——
    T("zhusha", "朱砂", "cn", "文创 / 国风 / 文化", "vermilion", "vert", ("design", "edu"),
      decor=("paper",), photo="ph-arch", card="white", chip="tag", head="brush", bullet="ring",
      cn="serif", latin="playfair", icons={"projects": "feather", "skills": "scroll", "jobs": "landmark"}),
    T("daiqing", "黛青", "cn", "出版 / 教育 / 茶文化", "dai", "center", ("edu", "design"),
      decor=("paper",), photo="ph-arch", card="white", chip="tag", head="brush", bullet="ring",
      cn="serif", latin="playfair", seal="印", icons={"projects": "feather", "skills": "scroll"}),
    T("zhuqing", "竹青", "cn", "教师 / 手作 / 生活美学", "bamboo", "card", ("edu", "service"),
      decor=("paper",), photo="ph-arch", ring="ring-pri", card="outline", chip="outline", head="brush",
      bullet="dot", cn="serif", latin="playfair", icons={"projects": "leaf", "skills": "scroll"}),
    # —— 卡通 ——
    T("mitao", "蜜桃汽水", "lively", "学生 / 校园 / 活泼", "peach", "stick", ("grad", "service"),
      decor=("blob",), photo="ph-blob", ring="ring off", card="sticker", chip="sticker", head="tag",
      bullet="dot", radius="round", latin="nunito", icons={"projects": "star", "skills": "heart"}),
    T("ningmeng", "柠檬苏打", "lively", "新媒体 / 学生 / 创意", "lemon", "banner", ("mkt", "grad"),
      decor=("wave", "burst"), photo="ph-circle", ring="ring", card="sticker", chip="sticker", head="tag",
      bullet="check", radius="round", latin="nunito", icons={"projects": "zap", "skills": "sun"}),
    T("bohe", "薄荷糖", "lively", "幼教 / 母婴 / 亲和向", "mint", "card", ("edu", "service"),
      decor=("dots",), photo="ph-squircle", ring="ring off", card="sticker", chip="sticker", head="pill",
      bullet="dot", radius="round", latin="nunito", icons={"projects": "sun", "skills": "heart"}),
    # —— 女性向 ——
    T("meigui", "玫瑰拿铁", "soft", "优雅 / 市场 / 公关 / 时尚", "rose", "banner", ("mkt", "biz", "service"),
      decor=("soft",), photo="ph-circle", ring="ring", card="shadow", chip="pill", head="underline",
      bullet="ring", radius="round", head_serif=True, latin="playfair",
      icons={"projects": "flower-2", "skills": "sparkles"}),
    T("shanhu", "珊瑚", "soft", "公关 / 时尚 / 品牌", "coral", "center", ("mkt", "service"),
      photo="ph-circle", card="white", chip="pill", head="center", bullet="dot", head_serif=True,
      latin="playfair", icons={"projects": "feather"}),
    T("dousha", "豆沙", "soft", "HR / 行政 / 心理咨询", "mauve", "block", ("office", "med"),
      decor=("clean",), photo="ph-circle", ring="ring-pri", card="tint", chip="pill", head="underline",
      bullet="dot", latin="outfit"),
    # —— 新媒体 ——
    T("zhuangse", "撞色橙", "vivid", "运营 / 电商 / 市场", "tangerine", "block", ("mkt",),
      decor=("burst",), photo="ph-rounded", ring="ring-pri", card="tint", chip="tag", head="underline",
      bullet="check", latin="outfit", icons={"projects": "palette"}),
    T("qingning", "青柠", "vivid", "设计 / 内容 / 独立创作者", "lime", "banner", ("design", "mkt"),
      decor=("flat", "dots"), photo="ph-rounded", ring="ring", card="tint", chip="outline", head="bar",
      bullet="dash", latin="space", icons={"projects": "pen-line"}),
    # —— 学生 ——
    T("tiankong", "天空蓝", "vivid", "应届 / 实习 / 校招", "sky", "card", ("grad",),
      decor=("dots",), photo="ph-circle", ring="ring off", card="white", chip="pill", head="pill",
      bullet="check", latin="outfit"),
    T("xiangrikui", "向日葵", "vivid", "社团 / 志愿者 / 活力向", "sunflower", "center", ("grad",),
      decor=("burst",), photo="ph-circle", ring="ring-pri", card="tint", chip="pill", head="center",
      bullet="dot", latin="nunito", icons={"projects": "award", "jobs": "flag"}),
    # —— 专业 ——
    T("yiliao", "医疗青", "plain", "医疗 / 护理 / 健康", "med", "side", ("med",),
      photo="ph-rounded", ring="ring", card="white", chip="outline", head="tile", bullet="dash", latin="dm",
      icons={"projects": "shield"}),
    T("nuanyang", "暖阳", "soft", "教师 / 培训 / 教育", "amber", "side", ("edu",), side="right",
      photo="ph-circle", ring="ring", card="tint", chip="pill", head="pill", bullet="check", latin="nunito",
      icons={"projects": "lightbulb", "jobs": "landmark"}),
    T("xiangya", "象牙", "academy", "学术 / 留学 / 研究", "ivory", "center", ("edu",),
      decor=("paper",), photo="ph-square", ring="ring-pri", card="white", chip="outline", head="center",
      bullet="dash", cn="serif", latin="playfair"),
    T("jianghong", "绛红", "academy", "法律 / 审计 / 合规", "oxblood", "time", ("fin",),
      decor=("paper",), photo="ph-rounded", ring="ring-pri", card="white", chip="outline", head="num",
      bullet="dash", head_serif=True, latin="playfair", icons={"projects": "scale", "jobs": "landmark"}),
    # —— v4.3 补缺口 ——
    T("duanzheng", "端正红", "formal", "公务员 / 事业单位 / 国企", "gongwen", "align", ("gov",),
      decor=("redrule", "paper"), photo="ph-square", ring="ring-pri", card="white", chip="outline",
      head="plain", bullet="dash", cn="serif", radius="sharp", center=True, mast="个人简历"),
    T("shimo", "石墨", "plain", "通用 / 不想太花哨", "graphite", "align", ("any", "gov", "tech", "fin"),
      photo="ph-square", card="outline", chip="outline", head="plain", bullet="dash", radius="sharp",
      latin="dm"),
    T("gongye", "工业橙", "industrial", "机械 / 电气 / 制造 / 施工", "industrial", "align", ("trade",),
      decor=("stripe",), photo="ph-square", card="white", chip="outline", head="num", bullet="check",
      radius="sharp", latin="jb", icons={"projects": "wrench", "jobs": "settings", "skills": "cpu"}),
    T("gongcheng", "工程蓝", "industrial", "土木 / 自动化 / 数据", "blueprint", "block", ("trade", "tech"),
      decor=("grid",), photo="ph-square", ring="ring-pri", card="tint", chip="outline", head="bar",
      bullet="dash", radius="sharp", latin="space", icons={"projects": "settings", "jobs": "wrench"}),
    T("yunbai", "云白", "plain", "护理 / 药企 / 医美 / 健康", "clinic", "time", ("med",),
      photo="ph-circle", ring="ring", card="tint", chip="pill", head="pill", bullet="check",
      latin="nunito", radius="round", icons={"projects": "heart"}),
    T("zazhi", "杂志", "editorial", "设计师 / 摄影师 / 独立创作者", "editorial", "edit", ("design", "mkt", "grad"),
      decor=("marks",), photo="ph-square", head="plain", bullet="dash", head_serif=True, latin="playfair",
      radius="sharp"),
]


def render_to(c, t, path, density="std", clean=False, pages=None):
    doc, th = engine.build_html(c, t, density=density, measure=not clean, pages=pages)
    io.open(path, "w", encoding="utf-8").write(doc)
    return doc, th


OVER, LOOSE = 99.5, 72.0  # 贴底线与半空线（填充率 %）


def decide_density(path, profile=None, pages=2):
    """逐页定密度档：溢出或贴底→tight，大面积半空→roomy，其余 std。返回 (每页的档, 每页每栏填充率)。"""
    fills = shoot.measure(path, pages, profile)
    ds = []
    for cols, over in fills:
        if not cols:
            ds.append("std")
        elif over or max(cols) > OVER:
            ds.append("tight")
        elif min(cols) < LOOSE:
            ds.append("roomy")
        else:
            ds.append("std")
    return tuple(ds), fills


def fit(c, t, path, clean=False, rounds=3, profile=None, fixed=None, pages=None):
    """渲染并逐页自动选密度档（调过的页不再回调），最多三轮；最后按 clean 落盘。
    fixed 给了就不自动选，直接用它（如 ("tight", "roomy") 或 ("std",)）。
    pages：1 或 2；默认读 c.get('pages', 2)。
    返回 (doc, th, 每页的档, 每页每栏填充率)。profile 并发时各线程自备 Chrome 配置目录。"""
    n_pages = int(pages if pages is not None else c.get("pages", 2))
    ds, fills = tuple(fixed[:n_pages]) if fixed else ("std",) * n_pages, []
    for _ in range(1 if fixed else rounds):
        render_to(c, t, path, ds, pages=n_pages)  # 带量尺脚本才量得了
        want, fills = decide_density(path, profile, pages=n_pages)
        nxt = tuple(w if d == "std" else d for w, d in zip(want, ds))
        if fixed or nxt == ds:
            break
        ds = nxt
    doc, th = render_to(c, t, path, ds, clean, pages=n_pages)
    return doc, th, ds, fills


def density_label(ds):
    return "std" if all(d == "std" for d in ds) else "/".join(d[0] for d in ds)


def build(keys=None, clean=False):
    os.makedirs(OUT, exist_ok=True)
    rows, done, warn = [], [], []
    for t in THEMES:
        if keys and t["key"] not in keys:
            continue
        path = os.path.join(OUT, "t-%s.html" % t["key"])
        doc, th, ds, fills = fit(C, t, path, clean)
        done.append((t, path))
        rows.append((t, th))
        a, b = th["_contrast"]
        if a < 4.5 or b < 4.5:
            warn.append("%s 文字对比度不足：主题色上 %.1f，强调色上 %.1f" % (t["key"], a, b))
        for i, (_cols, over) in enumerate(fills):
            if over:
                warn.append("%s 第%d页紧凑档也放不下，要删内容" % (t["key"], i + 1))
        print("built %-10s %s%s [%s] %6.1f KB" % (t["key"], LOOKS[t["look"]], t["name"], density_label(ds),
                                                len(doc.encode("utf-8")) / 1024.0))
        print("%s %s" % (t["key"], fills))
    if not keys:
        io.open(os.path.join(ROOT, "references", "theme-registry.md"), "w", encoding="utf-8").write(registry(rows))
    for w in warn:
        print("!! " + w)
    return done


def registry(rows):
    out = ["# 主题库 v4.3（%d 套，由 tools/build_themes.py 生成）" % len(rows), "",
           "每套 = 配色方案 × 构图 × 装饰语言 × 组件样式 × 字体。纸面一律浅色，证件照一律彩色。",
           "选主题先看人群，再看风格与构图。改主题 = 改 THEMES 表重跑。", "",
           "## 全部主题", "",
           "| 主题 | key | 风格 | 构图 | 人群 | 适合的人 | 主题色 | 强调色 |", "|---|---|---|---|---|---|---|---|"]
    for t, th in rows:
        s = engine.SCHEMES[t["scheme"]]
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            t["name"], t["key"], LOOKS[t["look"]], LAYOUT_NAMES[t["layout"]],
            "、".join(SCENES[x] for x in t["scenes"]), t["who"], s["pri"], s["acc"]))
    out += ["", "## 人群 × 风格", "", "格子里是主题名；空格就是这一格还没有主题。", "",
            "| 人群 | " + " | ".join(LOOKS.values()) + " |",
            "|---|" + "---|" * len(LOOKS)]
    for sk, sn in SCENES.items():
        cells, n = [], 0
        for lk in LOOKS:
            names = [t["name"] for t, _ in rows if sk in t["scenes"] and t["look"] == lk]
            n += len(names)
            cells.append("、".join(names))
        out.append("| %s（%d 套） | %s |" % (sn, n, " | ".join(cells)))
    out += ["", "## 构图", ""]
    for lk, ln in LAYOUT_NAMES.items():
        names = [t["name"] for t, _ in rows if t["layout"] == lk]
        out.append("- %s（%d 套）：%s" % (ln, len(names), "、".join(names) or "无"))
    return "\n".join(out) + "\n"


def sheet(page, cols=3, tile_w=520):
    keys = [t["key"] for t in THEMES if os.path.exists(os.path.join(SHOTS, "%s-%s.png" % (t["key"], page)))]
    for i in range(0, len(keys), 9):
        print(shoot.sheet([os.path.join(SHOTS, "%s-%s.png" % (k, page)) for k in keys[i:i + 9]],
                          os.path.join(SHOTS, "sheet-%s-%d.png" % (page, i // 9 + 1)), cols, tile_w), keys[i:i + 9])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # 重定向到文件时也固定写 UTF-8，不跟控制台编码走
    a = sys.argv[1:]
    if a and a[0] == "--sheet":
        sheet(a[1] if len(a) > 1 else "p1")
    else:
        keys = a[a.index("--only") + 1].split(",") if "--only" in a else None
        scale = int(a[a.index("--scale") + 1]) if "--scale" in a else 2
        done = build(keys, "--clean" in a)
        if "--shoot" in a:  # 量尺读数已随构建打印，这里只截图
            os.makedirs(SHOTS, exist_ok=True)
            for t, path in done:
                print(t["key"], shoot.shoot(path, os.path.join(SHOTS, t["key"]), 2, scale))
