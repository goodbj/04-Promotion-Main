# -*- coding: utf-8 -*-
"""探活：用 Chrome 真身 + 老泡儿真实 Default profile（不复制），看 6 家平台登录态。
只读导航，不发任何内容。
"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
# 老泡儿真实 Default profile 的登录态副本（非默认数据目录，Chrome 159 才允许远程调试）
UD = r"C:\Users\Administrator\AppData\Local\Temp\chrome_real_copy"

TARGETS = {
    "douyin": "https://creator.douyin.com/creator-micro/content/upload",
    "xiaohongshu": "https://creator.xiaohongshu.com/new/note-manager",
    "kuaishou": "https://cp.kuaishou.com/article/manage/video",
    "shipinhao": "https://channels.weixin.qq.com/platform/post/list",
    "bilibili": "https://member.bilibili.com/platform/home",
    "gzh": "https://mp.weixin.qq.com/",
}

only = sys.argv[1:] if len(sys.argv) > 1 else list(TARGETS)

with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(
        user_data_dir=UD,
        executable_path=CHROME,
        headless=False,
        args=["--no-first-run", "--no-default-browser-check",
              "--window-size=1440,960", "--window-position=100,60"],
        viewport={"width": 1400, "height": 900},
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.set_default_timeout(60000)
    for name in only:
        url = TARGETS[name]
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_timeout(4500)
            txt = page.inner_text("body")[:300].replace("\n", " | ")
            print(f"[{name}] URL={page.url[:140]}")
            print(f"[{name}] TITLE={page.title()[:100]}")
            print(f"[{name}] TEXT={txt[:260]}")
        except Exception as e:
            print(f"[{name}] ERR {type(e).__name__}: {str(e)[:160]}")
        print("-" * 60)
    ctx.close()
