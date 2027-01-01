# -*- coding: utf-8 -*-
"""录演示视频：Playwright 录屏 + edge-tts 旁白 + ffmpeg 合成 mp4。

用法（先启动两个 streamlit：8787 / 8788）：
    python record_demo.py
"""
from __future__ import annotations

import asyncio
import glob
import subprocess
import time
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
OUT = ROOT / "out"
RAW.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

MEETING_URL = "http://127.0.0.1:8787"
JOB_URL = "http://127.0.0.1:8788"
VOICE = "zh-CN-XiaoxiaoNeural"


def _find_ffmpeg() -> str:
    candidates = [
        r"C:\Program Files (x86)\AudioConversion\ffmpeg.exe",
        r"C:\Program Files (x86)\WMeiPlayer\ffmpeg.exe",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit("没找到 ffmpeg：装 imageio-ffmpeg，或把 ffmpeg.exe 放进 PATH")


FFMPEG = _find_ffmpeg()

MEETING_NARRATION = (
    "这是会议纪要 Agent。把一段会议转写文本贴进来，点生成纪要。"
    "模型会拆出摘要、决议、待办和待确认的问题，每条待办都有负责人和截止时间。"
    "这些字段由 Pydantic 校验，校验失败会把错误信息回传模型重试。"
    "确认之后，待办写进本地数据库，还能导出成日历文件。"
    "追问的时候，模型自己决定要不要调用工具查库。"
)

JOB_NARRATION = (
    "这是求职雷达 Agent。左边是简历，右边是岗位描述。"
    "点开始匹配，它先把岗位要求拆成必选和加分两类，再按维度打分。"
    "每一项分数都要求引用简历原文当证据，找不到就留空。"
    "下面是缺口和改写建议，还有一份面试前别说错的清单。"
    "最后可以一键记进投递台账。"
)


def record(name: str, url: str, script) -> Path:
    """录一段浏览器操作，返回 webm 路径。"""
    before = set(glob.glob(str(RAW / "*.webm")))
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(RAW),
            record_video_size={"width": 1280, "height": 720},
        )
        page = ctx.new_page()
        page.goto(url, wait_until="networkidle", timeout=90_000)
        page.wait_for_timeout(2500)
        script(page)
        ctx.close()
        browser.close()
    after = set(glob.glob(str(RAW / "*.webm")))
    new = sorted(after - before, key=lambda f: Path(f).stat().st_mtime)
    if not new:
        raise RuntimeError("没有录到视频")
    target = RAW / f"{name}.webm"
    Path(new[-1]).replace(target)
    return target


def meeting_script(page):
    page.wait_for_timeout(1500)
    page.get_by_role("button", name="生成纪要").click()
    page.wait_for_selector("text=已保存", timeout=240000)
    page.wait_for_timeout(3000)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(3000)
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(3000)
    page.get_by_role("tab", name="② 待办清单").click()
    page.wait_for_timeout(4000)
    page.get_by_role("tab", name="③ 追问").click()
    page.wait_for_timeout(4000)
    page.mouse.wheel(0, 300)
    page.wait_for_timeout(4000)


def job_script(page):
    page.wait_for_timeout(1500)
    page.get_by_role("button", name="开始匹配").click()
    page.wait_for_selector("text=匹配分", timeout=240000)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(2500)


async def _tts(text: str, out: Path) -> None:
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(out))


def make_voice(text: str, name: str) -> Path:
    out = OUT / f"{name}_voice.mp3"
    asyncio.run(_tts(text, out))
    return out


def mux(video: Path, voice: Path, out: Path) -> None:
    """视频 + 旁白 → mp4；旁白短了就静音补齐，按视频长度收尾。"""
    cmd = [
        FFMPEG, "-y",
        "-i", str(video),
        "-i", str(voice),
        "-filter_complex", "[1:a]apad[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    print("录制会议纪要 Agent ...")
    v1 = record("meeting", MEETING_URL, meeting_script)
    print("   ->", v1)

    print("录制求职雷达 Agent ...")
    v2 = record("job", JOB_URL, job_script)
    print("   ->", v2)

    print("生成旁白 ...")
    a1 = make_voice(MEETING_NARRATION, "meeting")
    a2 = make_voice(JOB_NARRATION, "job")

    print("合成 mp4 ...")
    mux(v1, a1, OUT / "meeting_minutes_agent_demo.mp4")
    mux(v2, a2, OUT / "job_radar_agent_demo.mp4")
    print("完成：", OUT)


if __name__ == "__main__":
    main()
