# 立体纸艺工坊 · Papercraft Studio

> 用纯代码生成手工立体书风格的单文件 HTML 页面，无需生图模型。
> Generate pop-up papercraft style single-file HTML pages with pure code — no image models needed.

GitHub 仓库 / Repository: https://github.com/lujianjun1978730/papercraft-studio

---

## 中文说明

### 这是什么

立体纸艺工坊是一个 Muse 技能（也可独立运行脚本）：它把场景拆成多层剪纸一样的纸片（山峦、云朵、松树、小屋、灯塔、楼宇、蘑菇等），由远到近叠放，每层带纸张纹理与投影。页面打开时纸片像翻开立体书一样依次展开立起，移动鼠标或手指滑动时各层以不同幅度错动，形成真实纵深；点击纸片会弹跳，并有小纸屑飘落。

全部图形由 Python 标准库程序化绘制（SVG 路径），不调用任何生图模型；产物是自包含的单文件 HTML，无任何外部资源依赖，双击即可在浏览器打开。

### 功能一览

- 4 个主题：山间小屋、海边灯塔、城市夜景、森林探险
- 5 套配色：晨光、暮色、春日、冬雪、糖果
- 纸片层数 2～8 可调（建议 4～6）
- 标题与副标题文案可自定义
- 立体书展开入场动画、鼠标/触摸视差、点击弹跳、飘落纸屑
- 自带自测脚本（19 项检查），交付前一键验证

### 快速开始

```bash
# 查看主题与配色
python3 scripts/papercraft.py themes

# 生成一个页面
python3 scripts/papercraft.py generate --theme 山间小屋 --palette 晨光 --layers 5 \
  --title "我们的旅行" --subtitle "下一站，山里见" --output 旅行页.html

# 生成演示页
python3 scripts/papercraft.py demo
```

### 文件结构

```text
papercraft-studio/
├── SKILL.md               # 技能说明（Muse 读取）
├── 使用说明.txt            # 中文使用说明
├── 测试记录.md             # 实测记录（19 项全过）
├── README.md               # 本文件
├── scripts/
│   ├── papercraft.py       # 生成器（仅标准库）
│   └── test_papercraft.py  # 自测脚本
├── examples/
│   └── 演示-立体纸艺.html   # 演示页
└── images/                 # 封面图与示意图
```

### 安装说明

**方式一：作为 Muse 技能安装**

1. 下载本仓库的 ZIP 包并解压（或克隆仓库）。
2. 把整个 `papercraft-studio` 文件夹放到 `~/workspace/custom-skills/papercraft-studio/`。
3. 确认文件夹内有 `SKILL.md`，Muse 会自动识别该技能。
4. 在对话里说出需求即可触发使用，例如：「帮我做一个立体书风格的生日贺卡，标题写生日快乐」。

**方式二：直接运行脚本**

1. 环境要求：Python 3.9 或更高版本，无需安装任何第三方包（仅用标准库）。
2. 进入技能目录后运行：

```bash
cd papercraft-studio
python3 scripts/papercraft.py themes
python3 scripts/papercraft.py generate --theme 海边灯塔 --palette 冬雪 --layers 5 --title "给远方的你" --output 贺卡.html
python3 scripts/test_papercraft.py   # 自测：看到「全部通过」即为正常
```

3. 用浏览器打开生成的 HTML 即可查看效果。

---

## English

### What is this

Papercraft Studio is a Muse skill (the script also runs standalone) that builds pop-up-book style web pages from layered paper-cut shapes — mountains, clouds, pines, a cabin, a lighthouse, city skylines, mushrooms — stacked far-to-near, each layer carrying paper texture and a soft drop shadow. On load, the layers unfold upright like a pop-up book; moving the mouse or finger shifts layers by different amounts for real parallax depth; clicking a layer makes it bounce, with paper bits drifting down.

Every shape is drawn procedurally with the Python standard library (SVG paths). No image-generation model is used. The output is a single self-contained HTML file with zero external dependencies — just open it in a browser.

### Features

- 4 themes: Mountain Cabin, Seaside Lighthouse, City Night, Forest Adventure
- 5 palettes: Morning Glow, Dusk, Spring, Winter Snow, Candy
- Adjustable layer count (2–8, 4–6 recommended)
- Custom title and subtitle text
- Pop-up entrance animation, mouse/touch parallax, click-to-bounce, falling paper bits
- Built-in self-test script (19 checks)

### Quick start

```bash
# List themes and palettes
python3 scripts/papercraft.py themes

# Generate a page
python3 scripts/papercraft.py generate --theme 山间小屋 --palette 晨光 --layers 5 \
  --title "Our Trip" --subtitle "Next stop: the mountains" --output trip.html

# Generate the demo page
python3 scripts/papercraft.py demo
```

Note: theme and palette names are Chinese (e.g. 山间小屋 = Mountain Cabin, 晨光 = Morning Glow). Run `themes` to see all options with descriptions.

### File structure

```text
papercraft-studio/
├── SKILL.md               # Skill definition (read by Muse)
├── 使用说明.txt            # Chinese user guide
├── 测试记录.md             # Test record (19/19 passed)
├── README.md               # This file
├── scripts/
│   ├── papercraft.py       # Generator (standard library only)
│   └── test_papercraft.py  # Self-test script
├── examples/
│   └── 演示-立体纸艺.html   # Demo page
└── images/                 # Cover and diagram images
```

### Installation

**Option 1: Install as a Muse skill**

1. Download and unzip this repository (or clone it).
2. Place the whole `papercraft-studio` folder at `~/workspace/custom-skills/papercraft-studio/`.
3. Make sure `SKILL.md` is inside the folder; Muse will pick the skill up automatically.
4. Just describe what you want in chat, e.g. "Make me a pop-up-book style birthday card titled Happy Birthday".

**Option 2: Run the script directly**

1. Requirement: Python 3.9 or newer. No third-party packages needed (standard library only).
2. From the skill folder, run:

```bash
cd papercraft-studio
python3 scripts/papercraft.py themes
python3 scripts/papercraft.py generate --theme 海边灯塔 --palette 冬雪 --layers 5 --title "For You" --output card.html
python3 scripts/test_papercraft.py   # self-test: expect "全部通过" (all passed)
```

3. Open the generated HTML file in any browser.

---

## 许可 / License

本技能的主题、配色与图形均为原创程序化生成，不含任何第三方素材；生成物可自由使用与商用。
All themes, palettes and shapes are original procedural creations with no third-party assets. Generated pages may be used freely, including commercially.
