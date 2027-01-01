# -*- coding: utf-8 -*-
"""给两个项目截图，放到「成果展示」目录。

先启动：8787（会议纪要）、8788（求职雷达），再运行本脚本。
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)


def shot(page, name: str):
    page.screenshot(path=str(OUT / name))
    print("saved", name)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 1280, "height": 900})

    # ---- 会议纪要 Agent ----
    page.goto("http://127.0.0.1:8787", wait_until="networkidle", timeout=90000)
    page.wait_for_timeout(4000)
    shot(page, "01_会议纪要_首页.png")

    page.get_by_role("button", name="生成纪要").click()
    page.wait_for_selector("text=已保存", timeout=180000)
    page.wait_for_timeout(1500)
    shot(page, "02_会议纪要_生成结果.png")

    page.mouse.wheel(0, 500)
    page.wait_for_timeout(1500)
    shot(page, "03_会议纪要_待办表格.png")

    page.get_by_role("tab", name="② 待办清单").click()
    page.wait_for_timeout(2500)
    shot(page, "04_会议纪要_待办清单.png")

    # ---- 求职雷达 Agent ----
    page.goto("http://127.0.0.1:8788", wait_until="networkidle", timeout=90000)
    page.wait_for_timeout(4000)
    shot(page, "05_求职雷达_首页.png")

    page.get_by_role("button", name="开始匹配").click()
    page.wait_for_selector("text=匹配分", timeout=180000)
    page.wait_for_timeout(1500)
    shot(page, "06_求职雷达_匹配结果.png")

    page.mouse.wheel(0, 600)
    page.wait_for_timeout(1500)
    shot(page, "07_求职雷达_维度表.png")

    page.mouse.wheel(0, 700)
    page.wait_for_timeout(1500)
    shot(page, "08_求职雷达_缺口与改写建议.png")

    browser.close()
print("done ->", OUT)
