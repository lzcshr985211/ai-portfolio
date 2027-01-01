# -*- coding: utf-8 -*-
"""弹窗填 API Key：写入两个项目的 .env（只存本机，不会上传）。

双击 fill_key.bat 运行，或：
    python fill_api_key.py
"""
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

ROOT = Path(__file__).resolve().parent
ENVS = [ROOT / "meeting-minutes-agent" / ".env", ROOT / "job-radar-agent" / ".env"]
KEY_NAME = "DEEPSEEK_API_KEY"


def write_key(key: str) -> list[str]:
    """把 key 写进两个 .env；文件不存在就先从 .env.example 复制一份。"""
    changed = []
    for env in ENVS:
        if not env.exists():
            example = env.with_name(".env.example")
            if not example.exists():
                raise FileNotFoundError(f"找不到 {example}")
            env.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
        lines = env.read_text(encoding="utf-8").splitlines()
        found, out = False, []
        for line in lines:
            if line.startswith(KEY_NAME + "="):
                out.append(f"{KEY_NAME}={key}")
                found = True
            else:
                out.append(line)
        if not found:
            out.append(f"{KEY_NAME}={key}")
        env.write_text("\n".join(out) + "\n", encoding="utf-8")
        changed.append(str(env))
    return changed


def main():
    root = tk.Tk()
    root.title("填写 API Key")
    root.geometry("600x300")

    tk.Label(
        root,
        text="把 API Key 粘贴到下面，点保存（只写到本机两个 .env，不会上传）",
        wraplength=560, justify="left",
    ).pack(padx=16, pady=(16, 8), anchor="w")

    tk.Label(
        root,
        text="DeepSeek：platform.deepseek.com → API keys → 创建。\n"
             "用别的 OpenAI 兼容服务就改 .env 里的 LLM_BASE_URL / LLM_MODEL 两行。",
        fg="#666666", wraplength=560, justify="left",
    ).pack(padx=16, pady=(0, 10), anchor="w")

    entry = tk.Entry(root, show="•", width=64)
    entry.pack(padx=16, pady=4, anchor="w")
    entry.focus_set()

    def save():
        key = entry.get().strip()
        if not key:
            messagebox.showwarning("等一下", "输入框是空的，先把 key 粘进去。")
            return
        if key == "sk-替换成你的key" or "替换" in key:
            messagebox.showwarning("等一下", "还是占位符呢，换成真的 key。")
            return
        try:
            write_key(key)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("写不进去", str(exc))
            return
        messagebox.showinfo("好了", "已写入两个 .env。\n可以关掉这个窗口了——之后跟我说一声我跑真模型。")

    tk.Button(root, text="保存", width=14, command=save).pack(padx=16, pady=8, anchor="w")
    root.mainloop()


if __name__ == "__main__":
    main()
