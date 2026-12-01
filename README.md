# resume-sop · 简历主题引擎 + 质检 SOP

**一句话**：别人用 AI 生成简历，这个 skill 把 AI 当员工用——它问你、你答它、它落笔、你查账。主题库负责"好看"，六步工序 + 红蓝对抗负责"过硬"，不过线的简历不出厂。

> **🙋 普通人零门槛入口（不用装任何编程工具）**：直接复制 [2 段万能提示词（豆包 / DeepSeek / ChatGPT 通用）](references/quick-prompts.md)，2 分钟就能跑通「先体检反问 → 不编数字 → 真实改写 → HR 6 秒拷问」。
>
> **👀 在线逛 32 套简历试衣间**：[GitHub Pages 在线预览](https://aceyuan361.github.io/resume-sop/)（或本地打开 [references/gallery.html](references/gallery.html)）

![主题册](references/gallery-shot.png)

## 这是什么

一个可直接开源的简历制作 skill，两部分：

1. **主题引擎**（`tools/`）：简历内容 × 主题配方 → 单文件 HTML → PDF。32 套主题 = 10 种构图 × 11 种风格，按 13 类人群分好类；**支持 1 页版（应届/5 年内）与 2 页版（资深）**，全行业通用（动态章节标题、非技术模块自动优雅隐藏），自动适配 Windows Chrome/Edge 与 macOS/Linux 浏览器。
2. **生产 SOP**（`SKILL.md` + `references/`）：**v5.0 面向普通人「3 轮一遍出成品」**（4 类场景自动分流 → 一次高效补料 → 试衣间挑选直接出 PDF），红蓝对抗质检（HR 六秒 / ATS 机器 / 零编造对账 / 视觉看图验收）在后台自动跑完，交付时附清爽的《出厂体检卡》。

**内置演示内容为虚构人物"苏晚晴"**（AI 生成证件照），所有公司、学校、数字均为演示用假数据。换你自己的数据只需要改一个文件。

## 怎么用（agent 里）

1. 内容先做对：agent 追问你的经历和数字，整理、重写、去 AI 味。
2. 试衣：agent 用**你自己的简历**排 4–6 套候选主题，生成一页「试衣间」在浏览器里打开。
3. 你挑：点「复制选型」，把那行字粘贴给 agent。也可以混搭（"时间轴的排版，换成酒红的配色"）。
4. 出厂：agent 渲染 HTML 和 PDF，看截图、走红蓝对抗，不过线不交付。

想先找感觉，直接打开 [references/gallery.html](references/gallery.html)：32 套主题的样册，按人群 / 风格 / 构图筛，星标几套对比，点开看两页大图。

## 快速开始

```bash
python tools/build_themes.py                      # 构建 32 套主题（自动逐页选密度）
python tools/build_themes.py --only shenkong --shoot   # 只构建一套并截逐页图
python tools/build_gallery.py --reuse             # 生成主题册 references/gallery.html
python tools/check_gallery.py                     # 主题册自检：五个宽度截图 + 四种交互状态
python tools/export_pdfs.py                       # 导出 32 份 PDF 并栅格化拼核对墙
python tools/build_themes.py --shoot              # 重出全部逐页截图。改过引擎里的样式要跑：默认构建不重出截图
python tools/build_themes.py --sheet p1           # 用截图重拼第 1 页验收墙（第 2 页是 --sheet p2）

# 用自己的简历：试衣间 + 成品（应届/5 年内加 --pages 1，无照片加 --no-photo）
python tools/build_gallery.py --content 我的简历.py --only zhusha,daiqing,zhuqing --pages 1 --out 试衣间.html --open
python tools/render.py --content 我的简历.py --theme zhusha --pages 1 --out ./我的简历 --pdf
```

依赖：Python 3.10+、Pillow、Chrome 或 Windows 自带 Edge（自动检测，无需手动配路径）。字体与图标已内嵌（`assets/`），离线可用。

## 换成你的数据

照 `tools/content_demo.py` 的字段写一份 `C`（名字、联系方式、简介、项目、工作经历、技能、教育等），`--content` 指向它即可。要点：

- `photo` 指向你的证件照；留空是无照片版（布局已验证）
- 每段经历 1–3 条带数字的要点，数字会自动进微型条形图和职业路径图
- 不编数字——每个数字都会在面试被反向核验

## 主题怎么分类

三根互相独立的轴，见 `references/theme-registry.md`（构建时自动生成，含「人群 × 风格」缺口矩阵）：

- **人群**（可多选）：互联网·技术 / 产品·设计·创意 / 金融·法律·财务 / 管理·咨询 / 医疗·健康 / 教育·科研·留学 / 公务员·国企·事业编 / 运营·新媒体·电商 / 文职·行政·HR / 工程·制造·实业 / 餐饮·酒店·零售·服务 / 应届·实习 / 通用
- **风格**：简约 / 商务稳重 / 科技 / 温柔暖调 / 活泼可爱 / 中式 / 明快撞色 / 学术严谨 / 公文庄重 / 工业硬朗 / 杂志编辑
- **构图**：横幅 / 侧栏 / 名片 / 居中 / 色块名 / 时间轴 / 竖排 / 贴纸 / 左齐抬头 / 杂志

引擎内置的硬规则：纸面一律浅色、证件照永远彩色无滤镜、文字对比度不低于 4.5。

## 质检（不过线不出厂）

- 红队 A「HR 六秒」：只看 6 秒，复述不出岗位 + 数字 + 印象 = 挂
- 红队 B「ATS 机器」：纯文本抽取模拟解析，丢字段 = 挂
- 红队 C「AI 味侦探」：六项特征全扫（`references/ai-flavor-checklist.md`）
- 视觉密采 D：无头浏览器渲染截图，执行者必须真的看图

## 目录结构

```
resume-sop/
├── SKILL.md                 # 六步工序 + 试衣间 + 红蓝对抗（给 agent 读的主文件）
├── README.md
├── assets/                  # 内嵌字体、品牌与线性图标、调色板库、演示照片
├── references/
│   ├── gallery.html         # 主题册（单文件，32 套预览）
│   ├── theme-registry.md    # 选型表 + 缺口矩阵（自动生成）
│   ├── design-spec.md       # 设计系统与历轮教训（改样式前必读）
│   ├── red-team.md / ai-flavor-checklist.md / step-prompts.md / final-check.md
│   ├── themes/              # 构建产物：t-<key>.html × 32
│   └── pdf/                 # 导出产物：t-<key>.pdf × 32
├── tools/                   # 引擎、主题表、主题册生成、单套渲染、自检
└── test/                    # 截图、验收墙、PDF 栅格化核对产物
```

## 许可证

[MIT License](./LICENSE)。演示人物「苏晚晴」与照片为虚构 / AI 生成，不对应任何真人；使用真实数据时请自行脱敏。
