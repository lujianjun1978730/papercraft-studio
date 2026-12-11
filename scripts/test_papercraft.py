#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
立体纸艺工坊 · 自测脚本
真实运行生成流程并逐项断言检查，全部通过时打印「全部通过」并以退出码 0 结束。
用法：python3 scripts/test_papercraft.py
"""

import os
import re
import subprocess
import sys
import tempfile

脚本目录 = os.path.dirname(os.path.abspath(__file__))
生成器 = os.path.join(脚本目录, "papercraft.py")

通过数 = 0
失败列表 = []


def 检查(名称, 条件, 详情=""):
    global 通过数
    if 条件:
        通过数 += 1
        print(f"[通过] {名称}" + (f"（{详情}）" if 详情 else ""))
    else:
        失败列表.append(名称)
        print(f"[失败] {名称}" + (f"（{详情}）" if 详情 else ""))


def 运行生成(输出路径, 主题="山间小屋", 配色="晨光", 层数=5, 标题="测试标题"):
    """调用生成器子进程，返回 (退出码, 标准输出)。"""
    结果 = subprocess.run(
        [sys.executable, 生成器, "generate",
         "--theme", 主题, "--palette", 配色,
         "--layers", str(层数), "--title", 标题,
         "--subtitle", "测试副标题", "--output", 输出路径],
        capture_output=True, text=True, encoding="utf-8",
    )
    return 结果.returncode, 结果.stdout + 结果.stderr


def 读取(路径):
    with open(路径, encoding="utf-8") as f:
        return f.read()


def 主入口():
    with tempfile.TemporaryDirectory() as 临时目录:
        # 1. 基本生成：文件存在、退出码为 0
        路径1 = os.path.join(临时目录, "测试1.html")
        码, 输出 = 运行生成(路径1, 层数=5, 标题="山间小屋测试")
        检查("生成命令退出码为 0", 码 == 0, f"退出码={码}")
        检查("生成的 HTML 文件存在", os.path.isfile(路径1))
        if not os.path.isfile(路径1):
            print("文件不存在，后续检查无法继续。")
            return 1
        内容 = 读取(路径1)

        # 2. 分层结构：layer 元素数量与层数参数一致
        层数统计 = len(re.findall(r'class="layer"', 内容))
        检查("分层数量与参数一致（5 层）", 层数统计 == 5, f"实际 {层数统计} 层")

        # 3. 无外部资源引用：没有 src/href 指向 http、没有外部 link/script/img
        外部引用 = re.findall(r'(?:src|href)\s*=\s*["\']https?://', 内容)
        外部引用 += re.findall(r'url\(\s*["\']?https?://', 内容)
        外部引用 += re.findall(r'<link\b', 内容)
        外部引用 += re.findall(r'<script[^>]+\bsrc\s*=', 内容)
        外部引用 += re.findall(r'<img\b', 内容)
        检查("无外部 http 资源引用（单文件自包含）", len(外部引用) == 0,
             f"发现 {len(外部引用)} 处外部引用" if 外部引用 else "未发现外部引用")

        # 4. 包含标题文案
        检查("包含标题文案", "山间小屋测试" in 内容)
        检查("包含副标题文案", "测试副标题" in 内容)

        # 5. 文件大小合理（5KB ~ 500KB）
        大小 = os.path.getsize(路径1)
        检查("文件大小合理（5KB~500KB）", 5_000 <= 大小 <= 500_000, f"{大小} 字节")

        # 6. 立体纸艺关键结构：展开动画、视差脚本、纸纹
        检查("包含展开（pop-up）入场动画", "展开入场" in 内容)
        检查("包含视差脚本", "移动视差" in 内容)
        检查("包含纸张纹理（内嵌噪点）", "feTurbulence" in 内容)

        # 7. 不同层数
        路径2 = os.path.join(临时目录, "测试2.html")
        码2, _ = 运行生成(路径2, 层数=3, 标题="三层测试")
        层数2 = len(re.findall(r'class="layer"', 读取(路径2))) if 码2 == 0 else -1
        检查("层数参数 3 时生成 3 层", 码2 == 0 and 层数2 == 3, f"实际 {层数2} 层")

        # 8. 不同主题与配色都能生成
        for 主题, 配色 in [("海边灯塔", "冬雪"), ("城市夜景", "暮色"), ("森林探险", "春日"), ("山间小屋", "糖果")]:
            路径 = os.path.join(临时目录, f"{主题}.html")
            码x, _ = 运行生成(路径, 主题=主题, 配色=配色, 层数=4, 标题=主题)
            好 = 码x == 0 and os.path.isfile(路径) and 主题 in 读取(路径)
            检查(f"主题「{主题}」+ 配色「{配色}」可生成", 好)

        # 9. themes 子命令
        结果 = subprocess.run([sys.executable, 生成器, "themes"],
                              capture_output=True, text=True, encoding="utf-8")
        检查("themes 子命令列出主题与配色",
             结果.returncode == 0 and "山间小屋" in 结果.stdout and "晨光" in 结果.stdout)

        # 10. demo 子命令
        演示路径 = os.path.join(临时目录, "演示.html")
        结果 = subprocess.run([sys.executable, 生成器, "demo", "--output", 演示路径],
                              capture_output=True, text=True, encoding="utf-8")
        检查("demo 子命令生成演示页",
             结果.returncode == 0 and os.path.isfile(演示路径) and "立体纸艺演示" in 读取(演示路径))

        # 11. 非法主题应报错（退出码非 0）
        结果 = subprocess.run([sys.executable, 生成器, "generate", "--theme", "不存在的主题",
                               "--output", os.path.join(临时目录, "坏.html")],
                              capture_output=True, text=True, encoding="utf-8")
        检查("非法主题报错且退出码非 0", 结果.returncode != 0)

        # 12. --help 可用
        结果 = subprocess.run([sys.executable, 生成器, "generate", "--help"],
                              capture_output=True, text=True, encoding="utf-8")
        检查("generate --help 可用", 结果.returncode == 0 and "主题" in 结果.stdout)

    print()
    总数 = 通过数 + len(失败列表)
    print(f"检查完成：共 {总数} 项，通过 {通过数} 项，失败 {len(失败列表)} 项。")
    if 失败列表:
        print("失败项：" + "；".join(失败列表))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(主入口())
