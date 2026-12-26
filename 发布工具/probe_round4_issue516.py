# -*- coding: utf-8 -*-
"""Issue #516 第4轮探活：系统 Chrome 默认 user-data-dir + Profile 1 真窗口，逐家看登录态（只读）。

实测结论（2026-12-26）：Chrome 159 默认 user-data-dir 下 Playwright 的 --remote-debugging-pipe
同样被拒（DevTools remote debugging requires a non-default data directory），本脚本跑不通；
本轮实际改用 windows-mcp GUI 真窗口逐家实测（见 实发回执_Issue516_R4_20261226.md）。
本脚本留档备查，勿当作可用自动化。
"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UD = r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = r"E:\AI\orca_workspaces\04_Promotion\04_Promotion_Main\04_00\发布工具"

TARGETS = {
    "douyin": "https://creator.douyin.com/creator-micro/content/upload",
    "xiaohongshu": "https://creator.xiaohongshu.com/new/note-manager",
    "kuaishou": "https://cp.kuaishou.com/article/manage/video",
    "shipinhao": "https://channels.weixin.qq.com/platform/post/list",
    "gzh": "https://mp.weixin.qq.com/",
}

only = sys.argv[1:] if len(sys.argv) > 1 else list(TARGETS)

with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(
        UD, executable_path=CHROME, headless=False,
        args=["--profile-directory=Profile 1", "--no-first-run", "--no-default-browser-check",
              "--window-size=1440,960", "--window-position=100,60"],
        ignore_default_args=["--enable-automation"],
        viewport={"width": 1400, "height": 900},
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.set_default_timeout(60000)
    for name in only:
        url = TARGETS[name]
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_timeout(5000)
            txt = page.inner_text("body")[:400].replace("\n", " | ")
            print(f"[{name}] URL={page.url[:160]}")
            print(f"[{name}] TITLE={page.title()[:100]}")
            print(f"[{name}] TEXT={txt[:360]}")
            page.screenshot(path=f"{OUT}\\probe_r4_{name}.png")
        except Exception as e:
            print(f"[{name}] ERR {type(e).__name__}: {str(e)[:200]}")
        print("-" * 60)
    ctx.close()
