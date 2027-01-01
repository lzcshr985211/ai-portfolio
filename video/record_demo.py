# -*- coding: utf-8 -*-
"""录演示视频：Playwright 录屏（带鼠标） + edge-tts 旁白 + 字幕 + ffmpeg 合成 mp4。

用法（先启动两个 streamlit：8787 / 8788）：
    python record_demo.py
"""
from __future__ import annotations

import asyncio
import glob
import random
import re
import subprocess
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

# 屏幕录像里加一个鼠标圈，看起来像有人在点（Playwright 默认录不到鼠标）
CURSOR_JS = """
(() => {
  if (document.getElementById('__cursor')) return;
  const c = document.createElement('div');
  c.id = '__cursor';
  c.style.cssText = 'position:fixed;left:-40px;top:-40px;width:20px;height:20px;border-radius:50%;' +
    'background:rgba(255,90,90,.28);border:2px solid rgba(255,70,70,.9);' +
    'box-shadow:0 0 0 6px rgba(255,90,90,.12);pointer-events:none;z-index:2147483647;' +
    'transform:translate(-50%,-50%);transition:width .08s,height .08s;';
  document.documentElement.appendChild(c);
  document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
  document.addEventListener('mousedown', () => { c.style.width = '32px'; c.style.height = '32px'; }, true);
  document.addEventListener('mouseup', () => { c.style.width = '20px'; c.style.height = '20px'; }, true);
})();
"""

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


def human_click(page, locator, settle: int = 350) -> None:
    """像人一样：先把鼠标挪过去，停一下，再点。"""
    box = locator.bounding_box()
    if not box:
        raise RuntimeError("找不到要点的元素")
    cx = box["x"] + box["width"] / 2
    cy = box["y"] + box["height"] / 2
    sx = max(cx - 180 + random.randint(-40, 40), 5)
    sy = max(cy - 80 + random.randint(-30, 30), 5)
    page.mouse.move(sx, sy, steps=12)
    page.wait_for_timeout(random.randint(180, 320))
    page.mouse.move(cx, cy, steps=6)
    page.wait_for_timeout(random.randint(150, 260))
    page.mouse.down()
    page.wait_for_timeout(random.randint(60, 110))
    page.mouse.up()
    page.wait_for_timeout(settle)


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
        page.evaluate(CURSOR_JS)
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
    page.wait_for_timeout(1200)
    page.mouse.move(640, 400, steps=10)
    page.wait_for_timeout(400)
    human_click(page, page.get_by_role("button", name="生成纪要"))
    page.wait_for_selector("text=已保存", timeout=240000)
    page.wait_for_timeout(3000)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(3000)
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(3000)
    human_click(page, page.get_by_role("tab", name="② 待办清单"), settle=0)
    page.wait_for_timeout(4000)
    human_click(page, page.get_by_role("tab", name="③ 追问"), settle=0)
    page.wait_for_timeout(4000)
    page.mouse.wheel(0, 300)
    page.wait_for_timeout(4000)


def job_script(page):
    page.wait_for_timeout(1200)
    page.mouse.move(640, 400, steps=10)
    page.wait_for_timeout(400)
    human_click(page, page.get_by_role("button", name="开始匹配"))
    page.wait_for_selector("text=匹配分", timeout=240000)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(2500)
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(2500)


async def _tts(text: str, out_mp3: Path) -> None:
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(out_mp3))


def _split_chunks(text: str, max_len: int = 20) -> list[str]:
    """按句号切成整句字幕；太长就再按逗号切，避免一条字幕糊满屏。"""
    chunks: list[str] = []
    for sent in re.split(r"(?<=[。！？])", text):
        sent = sent.strip()
        if not sent:
            continue
        if len(sent) <= max_len:
            chunks.append(sent)
            continue
        buf = ""
        for part in re.split(r"(?<=[，,；;：:])", sent):
            if len(buf) + len(part) <= max_len:
                buf += part
            else:
                if buf:
                    chunks.append(buf)
                buf = part
        if buf:
            chunks.append(buf)
    return chunks


def _fmt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(text: str, mp3: Path, srt: Path) -> None:
    """按字数比例把整句字幕铺到音频时长上。"""
    total = video_duration(mp3)
    chunks = _split_chunks(text)
    total_chars = sum(len(c) for c in chunks) or 1
    lines, t = [], 0.0
    for i, c in enumerate(chunks, 1):
        d = total * len(c) / total_chars
        lines.append(f"{i}\n{_fmt_time(t)} --> {_fmt_time(t + d)}\n{c}\n")
        t += d
    srt.write_text("\n".join(lines), encoding="utf-8")


def make_voice(text: str, name: str) -> tuple[Path, Path]:
    mp3 = OUT / f"{name}_voice.mp3"
    srt = OUT / f"{name}_voice.srt"
    asyncio.run(_tts(text, mp3))
    build_srt(text, mp3, srt)
    return mp3, srt


def video_duration(path: Path) -> float:
    """从 ffmpeg 的 stderr 里读视频时长（秒）。"""
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", proc.stderr or "")
    if not m:
        return 0.0
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def _run_simple(video: Path, voice: Path, out: Path) -> None:
    dur = video_duration(video)
    cmd = [
        FFMPEG, "-y", "-i", str(video), "-i", str(voice),
        "-filter_complex", "[1:a]apad[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-t", f"{dur:.2f}", str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def mux(video: Path, voice: Path, out: Path, sub: Path | None = None) -> None:
    """视频 + 旁白 + 字幕 → mp4；按视频时长收尾。字幕烧不进去就退回无字幕版。"""
    if sub and sub.exists():
        dur = video_duration(video)
        style = "FontName=Microsoft YaHei,FontSize=16,Outline=1,Shadow=0,MarginV=18"
        cmd = [
            FFMPEG, "-y", "-i", str(video), "-i", str(voice),
            "-filter_complex",
            f"[0:v]subtitles={sub.name}:force_style='{style}'[v];[1:a]apad[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-t", f"{dur:.2f}", str(out),
        ]
        try:
            subprocess.run(cmd, check=True, cwd=str(OUT),
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            return
        except subprocess.CalledProcessError:
            print("字幕烧录失败，退回无字幕版")
    _run_simple(video, voice, out)


def main():
    print("录制会议纪要 Agent ...")
    v1 = record("meeting", MEETING_URL, meeting_script)
    print("   ->", v1)

    print("录制求职雷达 Agent ...")
    v2 = record("job", JOB_URL, job_script)
    print("   ->", v2)

    print("生成旁白 + 字幕 ...")
    a1, s1 = make_voice(MEETING_NARRATION, "meeting")
    a2, s2 = make_voice(JOB_NARRATION, "job")

    print("合成 mp4 ...")
    mux(v1, a1, OUT / "meeting_minutes_agent_demo.mp4", s1)
    mux(v2, a2, OUT / "job_radar_agent_demo.mp4", s2)
    print("完成：", OUT)


if __name__ == "__main__":
    main()
