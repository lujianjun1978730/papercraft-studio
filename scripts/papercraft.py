#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
立体纸艺工坊 · 生成器
用纯代码（SVG + CSS + JS）生成手工立体书风格的单文件 HTML 页面，
不需要任何生图模型，不依赖外部资源。
"""

import argparse
import math
import os
import random
import sys

# ---------------------------------------------------------------------------
# 内置主题与配色
# ---------------------------------------------------------------------------

# 主题：决定场景里出现哪些纸片元素
主题表 = {
    "山间小屋": {
        "说明": "层叠山峦、松树与一间小屋，适合旅行与自然主题",
        "元素": ["远山", "近山", "松树", "小屋", "云朵"],
        "默认标题": "山间小屋",
        "默认副标题": "推开窗，就是一整片山",
    },
    "海边灯塔": {
        "说明": "海浪、灯塔与帆船，适合夏日与远方主题",
        "元素": ["海面", "海浪", "灯塔", "帆船", "云朵"],
        "默认标题": "海边灯塔",
        "默认副标题": "灯光所到之处，都是归途",
    },
    "城市夜景": {
        "说明": "楼宇剪影与点点灯火，适合都市与夜晚主题",
        "元素": ["远楼", "近楼", "窗光", "月亮", "云朵"],
        "默认标题": "城市夜景",
        "默认副标题": "万家灯火，各有故事",
    },
    "森林探险": {
        "说明": "密林、蘑菇与小径，适合童话与探险主题",
        "元素": ["远林", "近林", "蘑菇", "小径", "云朵"],
        "默认标题": "森林探险",
        "默认副标题": "跟着脚印，走进故事里",
    },
}

# 配色：每套给出从远到近的纸片颜色阶梯（远层浅、近层深，营造纵深）
配色表 = {
    "晨光": {
        "说明": "清晨的暖金色调，柔和明亮",
        "天空": ["#fdeeda", "#fbd9a8"],
        "层色": ["#f6c98f", "#eda96b", "#dd8a4e", "#c46a36", "#9c4f24", "#773a18"],
        "点缀": "#fff3d6",
        "文字": "#5b3a1e",
    },
    "暮色": {
        "说明": "黄昏紫橙渐变，浪漫沉静",
        "天空": ["#3b2d5e", "#c65d3b"],
        "层色": ["#7a5aa0", "#66488f", "#523a78", "#3f2c60", "#2d1f47", "#1d1430"],
        "点缀": "#ffd98a",
        "文字": "#fff6e8",
    },
    "春日": {
        "说明": "嫩绿与粉白，清新治愈",
        "天空": ["#eaf7e3", "#cdeec9"],
        "层色": ["#b5dd9d", "#93cc7c", "#71b45c", "#519a41", "#377a2c", "#24571c"],
        "点缀": "#ffb7c9",
        "文字": "#2c4a24",
    },
    "冬雪": {
        "说明": "蓝白冰雪，安静纯净",
        "天空": ["#e8f2fb", "#c9e0f4"],
        "层色": ["#c3d9ee", "#a3c2e0", "#7fa6cc", "#5d86b3", "#42658f", "#2c4768"],
        "点缀": "#ffffff",
        "文字": "#2c4768",
    },
    "糖果": {
        "说明": "粉蓝黄的活泼配色，适合儿童与节日",
        "天空": ["#fff0f6", "#ffe3ec"],
        "层色": ["#ffc2d4", "#ff9ebb", "#fb6f92", "#e84a72", "#c92a52", "#9c1538"],
        "点缀": "#ffe066",
        "文字": "#7a1030",
    },
}


# ---------------------------------------------------------------------------
# SVG 纸片路径程序化生成
# ---------------------------------------------------------------------------

def 山峦路径(宽, 基线, 振幅, 种子, 波峰数=5):
    """生成一条起伏的山峦轮廓路径（正弦叠加 + 随机扰动）。"""
    随机 = random.Random(种子)
    点 = []
    步数 = 60
    for i in range(步数 + 1):
        x = 宽 * i / 步数
        y = 基线
        y -= 振幅 * (0.55 + 0.45 * math.sin(i / 步数 * math.pi * 波峰数 + 种子))
        y -= 振幅 * 0.25 * math.sin(i / 步数 * math.pi * (波峰数 * 2 + 1) + 种子 * 2)
        y += 随机.uniform(-3, 3)
        点.append((round(x, 1), round(y, 1)))
    路径 = f"M{点[0][0]},{点[0][1]} "
    for x, y in 点[1:]:
        路径 += f"L{x},{y} "
    路径 += f"L{宽},600 L0,600 Z"
    return 路径


def 海浪路径(宽, 基线, 振幅, 种子):
    """生成一条平滑的海浪轮廓路径。"""
    点 = []
    步数 = 48
    for i in range(步数 + 1):
        x = 宽 * i / 步数
        y = 基线 - 振幅 * math.sin(i / 步数 * math.pi * 6 + 种子)
        点.append((round(x, 1), round(y, 1)))
    路径 = f"M{点[0][0]},{点[0][1]} "
    for x, y in 点[1:]:
        路径 += f"L{x},{y} "
    路径 += f"L{宽},600 L0,600 Z"
    return 路径


def 云朵图形(cx, cy, 缩放, 颜色):
    """生成一朵由椭圆拼成的纸片云。"""
    return (
        f'<g fill="{颜色}" opacity="0.95">'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{70*缩放:.0f}" ry="{26*缩放:.0f}"/>'
        f'<ellipse cx="{cx-38*缩放:.0f}" cy="{cy+6*缩放:.0f}" rx="{42*缩放:.0f}" ry="{20*缩放:.0f}"/>'
        f'<ellipse cx="{cx+40*缩放:.0f}" cy="{cy+6*缩放:.0f}" rx="{46*缩放:.0f}" ry="{21*缩放:.0f}"/>'
        f'<rect x="{cx-68*缩放:.0f}" y="{cy}" width="{136*缩放:.0f}" height="{24*缩放:.0f}"/>'
        f"</g>"
    )


def 松树图形(x, 基线, 高, 颜色):
    """生成一棵三角形叠层的纸片松树。"""
    宽 = 高 * 0.55
    return (
        f'<g fill="{颜色}">'
        f'<polygon points="{x},{基线-高} {x-宽/2:.0f},{基线-高*0.45:.0f} {x+宽/2:.0f},{基线-高*0.45:.0f}"/>'
        f'<polygon points="{x},{基线-高*0.72:.0f} {x-宽*0.62:.0f},{基线-高*0.15:.0f} {x+宽*0.62:.0f},{基线-高*0.15:.0f}"/>'
        f'<rect x="{x-4}" y="{基线-高*0.18:.0f}" width="8" height="{高*0.18:.0f}"/>'
        f"</g>"
    )


def 小屋图形(x, 基线, 颜色, 点缀色):
    """生成一间带烟囱与暖窗的纸片小屋。"""
    return (
        f'<g>'
        f'<rect x="{x-55}" y="{基线-62}" width="110" height="62" fill="{颜色}"/>'
        f'<polygon points="{x-68},{基线-62} {x},{基线-108} {x+68},{基线-62}" fill="{颜色}"/>'
        f'<rect x="{x+28}" y="{基线-98}" width="16" height="34" fill="{颜色}"/>'
        f'<rect x="{x-16}" y="{基线-42}" width="32" height="42" fill="{点缀色}" opacity="0.9"/>'
        f'<rect x="{x-44}" y="{基线-46}" width="20" height="20" fill="{点缀色}" opacity="0.9"/>'
        f'<rect x="{x+24}" y="{基线-46}" width="20" height="20" fill="{点缀色}" opacity="0.9"/>'
        f"</g>"
    )


def 灯塔图形(x, 基线, 颜色, 点缀色):
    """生成一座纸片灯塔，带光束。"""
    return (
        f'<g>'
        f'<polygon points="{x-16},{基线} {x-10},{基线-150} {x+10},{基线-150} {x+16},{基线}" fill="{颜色}"/>'
        f'<rect x="{x-13}" y="{基线-118}" width="26" height="16" fill="{点缀色}"/>'
        f'<rect x="{x-14}" y="{基线-78}" width="28" height="16" fill="{点缀色}"/>'
        f'<rect x="{x-12}" y="{基线-166}" width="24" height="18" fill="{点缀色}"/>'
        f'<polygon points="{x-16},{基线-166} {x},{基线-186} {x+16},{基线-166}" fill="{颜色}"/>'
        f'<polygon points="{x+12},{基线-158} {x+170},{基线-120} {x+170},{基线-84}" fill="{点缀色}" opacity="0.35"/>'
        f"</g>"
    )


def 帆船图形(x, 基线, 颜色, 点缀色):
    """生成一艘纸片帆船。"""
    return (
        f'<g>'
        f'<polygon points="{x},{基线-86} {x},{基线-14} {x+46},{基线-14}" fill="{点缀色}"/>'
        f'<polygon points="{x-4},{基线-70} {x-4},{基线-14} {x-36},{基线-14}" fill="{点缀色}" opacity="0.85"/>'
        f'<polygon points="{x-48},{基线-12} {x+56},{基线-12} {x+38},{基线+8} {x-30},{基线+8}" fill="{颜色}"/>'
        f"</g>"
    )


def 楼宇图形(宽, 基线, 颜色, 点缀色, 种子, 带窗=True):
    """生成一排纸片楼宇，可带亮窗。"""
    随机 = random.Random(种子)
    片段 = []
    x = -10
    while x < 宽:
        楼宽 = 随机.randint(46, 92)
        楼高 = 随机.randint(90, 230)
        片段.append(f'<rect x="{x}" y="{基线-楼高}" width="{楼宽}" height="{楼高}" fill="{颜色}"/>')
        if 带窗:
            for wy in range(基线 - 楼高 + 14, 基线 - 16, 22):
                for wx in range(x + 8, x + 楼宽 - 10, 18):
                    if 随机.random() < 0.42:
                        片段.append(
                            f'<rect x="{wx}" y="{wy}" width="8" height="11" fill="{点缀色}" opacity="0.9"/>'
                        )
        x += 楼宽 + 随机.randint(2, 10)
    return "".join(片段)


def 蘑菇图形(x, 基线, 大小, 颜色, 点缀色):
    """生成一朵纸片蘑菇。"""
    return (
        f'<g>'
        f'<rect x="{x-大小*0.18:.0f}" y="{基线-大小*0.55:.0f}" width="{大小*0.36:.0f}" height="{大小*0.55:.0f}" fill="{点缀色}"/>'
        f'<path d="M{x-大小:.0f},{基线-大小*0.5:.0f} A{大小:.0f},{大小*0.8:.0f} 0 0 1 {x+大小:.0f},{基线-大小*0.5:.0f} Z" fill="{颜色}"/>'
        f'<circle cx="{x-大小*0.4:.0f}" cy="{基线-大小*0.78:.0f}" r="{大小*0.14:.0f}" fill="{点缀色}"/>'
        f'<circle cx="{x+大小*0.3:.0f}" cy="{基线-大小*0.9:.0f}" r="{大小*0.11:.0f}" fill="{点缀色}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 单层 SVG 组装
# ---------------------------------------------------------------------------

def 生成单层(主题名, 层号, 总层数, 配色, 宽=960, 高=600):
    """按层号（0=最远）生成一层纸片的 SVG 内容。"""
    层色 = 配色["层色"]
    颜色 = 层色[min(层号, len(层色) - 1)]
    点缀 = 配色["点缀"]
    比例 = 层号 / max(总层数 - 1, 1)  # 0 远 → 1 近
    基线 = int(高 * (0.52 + 0.42 * 比例))
    种子 = 层号 * 17 + 3
    内容 = []

    if 层号 == 0:
        # 最远层：天空点缀（云 / 月亮）
        内容.append(云朵图形(180, 110, 1.0, 点缀))
        内容.append(云朵图形(760, 80, 0.8, 点缀))
        if 主题名 == "城市夜景":
            内容.append(f'<circle cx="820" cy="105" r="34" fill="{点缀}"/>')
            内容.append(f'<circle cx="806" cy="96" r="30" fill="{配色["天空"][0]}"/>')
        else:
            内容.append(f'<circle cx="820" cy="100" r="38" fill="{点缀}"/>')

    if 主题名 == "海边灯塔":
        内容.append(f'<path d="{海浪路径(宽, 基线, 10 + 层号 * 2, 种子)}" fill="{颜色}"/>')
        if 层号 == 总层数 - 2:
            内容.append(灯塔图形(760, 基线 + 26, 颜色, 点缀))
        if 层号 == 总层数 - 1:
            内容.append(帆船图形(300, 基线 + 30, 颜色, 点缀))
    elif 主题名 == "城市夜景":
        内容.append(楼宇图形(宽, 基线 + 40, 颜色, 点缀, 种子, 带窗=(层号 >= 1)))
    elif 主题名 == "森林探险":
        内容.append(f'<path d="{山峦路径(宽, 基线, 46, 种子, 波峰数=7)}" fill="{颜色}"/>')
        随机 = random.Random(种子)
        for _ in range(4 + 层号 * 2):
            内容.append(松树图形(随机.randint(40, 920), 基线 + 18, 随机.randint(60, 120), 颜色))
        if 层号 == 总层数 - 1:
            内容.append(蘑菇图形(210, 基线 + 60, 42, 颜色, 点缀))
            内容.append(蘑菇图形(700, 基线 + 74, 30, 颜色, 点缀))
            # 小径
            内容.append(
                f'<path d="M470,600 L492,{基线+20} L512,{基线+20} L560,600 Z" fill="{点缀}" opacity="0.55"/>'
            )
    else:  # 山间小屋（默认）
        内容.append(f'<path d="{山峦路径(宽, 基线, 60 - 层号 * 4, 种子, 波峰数=5)}" fill="{颜色}"/>')
        随机 = random.Random(种子)
        for _ in range(2 + 层号 * 2):
            内容.append(松树图形(随机.randint(40, 920), 基线 + 16, 随机.randint(52, 110), 颜色))
        if 层号 == 总层数 - 1:
            内容.append(小屋图形(480, 基线 + 66, 颜色, 点缀))

    return "".join(内容)


# ---------------------------------------------------------------------------
# HTML 组装
# ---------------------------------------------------------------------------

HTML模板 = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{标题}</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    min-height:100vh; display:flex; flex-direction:column; align-items:center; justify-content:center;
    background: linear-gradient(180deg, {天空上}, {天空下});
    font-family: "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
    overflow:hidden; padding:24px 12px;
  }}
  .舞台 {{
    position:relative; width:min(960px, 96vw); aspect-ratio: 960/600;
    border-radius:18px; overflow:hidden;
    box-shadow: 0 24px 60px rgba(0,0,0,.28), 0 4px 14px rgba(0,0,0,.18);
    background: linear-gradient(180deg, {天空上}, {天空下});
    perspective: 1200px;
  }}
  /* 纸张纹理：用内嵌 SVG 噪点叠加，不引用外部资源 */
  .舞台::after {{
    content:""; position:absolute; inset:0; pointer-events:none; opacity:.16; mix-blend-mode:multiply;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E");
  }}
  .layer {{
    position:absolute; inset:0; will-change:transform;
    filter: drop-shadow(0 -6px 6px rgba(0,0,0,.18));
    transform-origin: 50% 100%;
    animation: 展开入场 .9s cubic-bezier(.2,.9,.3,1.2) both;
    cursor:pointer;
  }}
  .layer svg {{ width:100%; height:100%; display:block; }}
  @keyframes 展开入场 {{
    from {{ transform: rotateX(72deg) translateY(38px); opacity:0; }}
    to   {{ transform: rotateX(0deg) translateY(0); opacity:1; }}
  }}
  .layer.弹跳 {{ animation: 纸片弹跳 .5s ease; }}
  @keyframes 纸片弹跳 {{
    0% {{ margin-top:0; }} 35% {{ margin-top:-16px; }} 70% {{ margin-top:5px; }} 100% {{ margin-top:0; }}
  }}
  .标题区 {{ text-align:center; margin-bottom:18px; color:{文字色}; z-index:5; }}
  .标题区 h1 {{ font-size:clamp(28px,5vw,46px); letter-spacing:.14em; font-weight:700; }}
  .标题区 p {{ margin-top:8px; font-size:clamp(13px,2vw,17px); opacity:.82; letter-spacing:.06em; }}
  .提示 {{ margin-top:16px; font-size:13px; color:{文字色}; opacity:.65; letter-spacing:.05em; }}
  .粒子 {{ position:absolute; top:-12px; border-radius:50%; pointer-events:none; opacity:.85;
    animation: 飘落 linear forwards; }}
  @keyframes 飘落 {{ to {{ transform: translateY(640px) translateX(30px) rotate(300deg); opacity:.1; }} }}
  @media (max-width:640px) {{ .提示 {{ font-size:12px; }} }}
</style>
</head>
<body>
  <div class="标题区"><h1>{标题}</h1><p>{副标题}</p></div>
  <div class="舞台" id="舞台">
{层HTML}
  </div>
  <div class="提示">移动鼠标或倾斜手机感受纸片视差 · 点击任意纸片会弹跳 · 由立体纸艺工坊生成</div>
<script>
  var 舞台 = document.getElementById('舞台');
  var 纸片层 = Array.prototype.slice.call(document.querySelectorAll('.layer'));
  // 视差：越靠前的纸片移动幅度越大，模拟立体书的纵深
  function 移动视差(nx, ny) {{
    纸片层.forEach(function(层, i) {{
      var 深度 = (i + 1) / 纸片层.length;
      层.style.translate = (nx * 22 * 深度) + 'px ' + (ny * 10 * 深度) + 'px';
    }});
  }}
  舞台.addEventListener('mousemove', function(e) {{
    var r = 舞台.getBoundingClientRect();
    移动视差((e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5);
  }});
  舞台.addEventListener('touchmove', function(e) {{
    var t = e.touches[0]; var r = 舞台.getBoundingClientRect();
    移动视差((t.clientX - r.left) / r.width - .5, (t.clientY - r.top) / r.height - .5);
  }}, {{passive:true}});
  // 点击纸片弹跳
  纸片层.forEach(function(层) {{
    层.addEventListener('click', function() {{
      层.classList.remove('弹跳'); void 层.offsetWidth; 层.classList.add('弹跳');
    }});
  }});
  // 飘落小纸屑
  var 颜色池 = ['{点缀色}', '#ffffff'];
  setInterval(function() {{
    var p = document.createElement('div'); p.className = '粒子';
    var s = 4 + Math.random() * 6;
    p.style.width = s + 'px'; p.style.height = s + 'px';
    p.style.left = (Math.random() * 100) + '%';
    p.style.background = 颜色池[Math.floor(Math.random() * 颜色池.length)];
    p.style.animationDuration = (4 + Math.random() * 4) + 's';
    舞台.appendChild(p);
    setTimeout(function() {{ p.remove(); }}, 8500);
  }}, 700);
</script>
</body>
</html>
"""


def 生成HTML(主题名, 配色名, 层数, 标题, 副标题):
    """组装完整的单文件 HTML 字符串。"""
    配色 = 配色表[配色名]
    层列表 = []
    for i in range(层数):
        内容 = 生成单层(主题名, i, 层数, 配色)
        延迟 = i * 0.14
        层列表.append(
            f'    <div class="layer" data-层号="{i}" style="animation-delay:{延迟:.2f}s">'
            f'<svg viewBox="0 0 960 600" preserveAspectRatio="xMidYMax slice">{内容}</svg></div>'
        )
    return HTML模板.format(
        标题=标题,
        副标题=副标题,
        天空上=配色["天空"][0],
        天空下=配色["天空"][1],
        文字色=配色["文字"],
        点缀色=配色["点缀"],
        层HTML="\n".join(层列表),
    )


# ---------------------------------------------------------------------------
# 子命令
# ---------------------------------------------------------------------------

def 命令_generate(参数):
    """生成一个立体纸艺 HTML 页面。"""
    if 参数.theme not in 主题表:
        print(f"错误：没有这个主题「{参数.theme}」。可用主题：{'、'.join(主题表)}", file=sys.stderr)
        return 2
    if 参数.palette not in 配色表:
        print(f"错误：没有这个配色「{参数.palette}」。可用配色：{'、'.join(配色表)}", file=sys.stderr)
        return 2
    if not (2 <= 参数.layers <= 8):
        print("错误：层数请填 2 到 8 之间的整数。", file=sys.stderr)
        return 2

    标题 = 参数.title or 主题表[参数.theme]["默认标题"]
    副标题 = 参数.subtitle or 主题表[参数.theme]["默认副标题"]
    html = 生成HTML(参数.theme, 参数.palette, 参数.layers, 标题, 副标题)

    输出 = 参数.output
    目录 = os.path.dirname(os.path.abspath(输出))
    os.makedirs(目录, exist_ok=True)
    with open(输出, "w", encoding="utf-8") as f:
        f.write(html)
    大小 = os.path.getsize(输出)
    print(f"生成成功：{输出}")
    print(f"主题：{参数.theme}｜配色：{参数.palette}｜层数：{参数.layers}｜标题：{标题}")
    print(f"文件大小：{大小} 字节。用浏览器打开即可查看，移动鼠标可感受纸片视差。")
    return 0


def 命令_themes(参数):
    """列出内置主题与配色。"""
    print("内置主题（--theme）：")
    for 名, 信息 in 主题表.items():
        print(f"  {名}：{信息['说明']}（元素：{'、'.join(信息['元素'])}）")
    print()
    print("内置配色（--palette）：")
    for 名, 信息 in 配色表.items():
        print(f"  {名}：{信息['说明']}")
    print()
    print("层数（--layers）：2 到 8，建议 4 到 6 层纵深感最好。")
    return 0


def 命令_demo(参数):
    """生成一个演示页，默认放到 examples/演示-立体纸艺.html。"""
    脚本目录 = os.path.dirname(os.path.abspath(__file__))
    默认输出 = os.path.join(os.path.dirname(脚本目录), "examples", "演示-立体纸艺.html")
    输出 = 参数.output or 默认输出
    html = 生成HTML("山间小屋", "晨光", 5, "立体纸艺演示", "纯代码生成的立体书效果，无需生图模型")
    os.makedirs(os.path.dirname(os.path.abspath(输出)), exist_ok=True)
    with open(输出, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"演示页已生成：{输出}")
    print("用浏览器打开：页面会以立体书展开动画入场，移动鼠标可看到分层视差，点击纸片会弹跳。")
    return 0


def 主入口(argv=None):
    解析器 = argparse.ArgumentParser(
        prog="papercraft.py",
        description="立体纸艺工坊：用纯代码生成手工立体书风格的单文件 HTML 页面。",
    )
    子 = 解析器.add_subparsers(dest="子命令")

    p_gen = 子.add_parser("generate", help="生成一个立体纸艺 HTML 页面")
    p_gen.add_argument("--theme", default="山间小屋", help="主题名，见 themes 子命令（默认：山间小屋）")
    p_gen.add_argument("--scene", default=None, help="场景类型（预留，等同于主题；填了会覆盖 --theme）")
    p_gen.add_argument("--palette", default="晨光", help="配色方案名（默认：晨光）")
    p_gen.add_argument("--layers", type=int, default=5, help="纸片层数，2 到 8（默认：5）")
    p_gen.add_argument("--title", default=None, help="页面标题文案（默认用主题默认标题）")
    p_gen.add_argument("--subtitle", default=None, help="页面副标题文案")
    p_gen.add_argument("--output", default="立体纸艺.html", help="输出 HTML 路径（默认：立体纸艺.html）")
    p_gen.set_defaults(函数=命令_generate)

    p_th = 子.add_parser("themes", help="列出内置主题与配色")
    p_th.set_defaults(函数=命令_themes)

    p_demo = 子.add_parser("demo", help="生成演示页（山间小屋 · 晨光 · 5 层）")
    p_demo.add_argument("--output", default=None, help="演示页输出路径（默认：examples/演示-立体纸艺.html）")
    p_demo.set_defaults(函数=命令_demo)

    参数 = 解析器.parse_args(argv)
    if not hasattr(参数, "函数"):
        解析器.print_help()
        return 0
    # --scene 覆盖 --theme（兼容两种叫法）
    if getattr(参数, "scene", None):
        参数.theme = 参数.scene
    return 参数.函数(参数)


if __name__ == "__main__":
    sys.exit(主入口())
