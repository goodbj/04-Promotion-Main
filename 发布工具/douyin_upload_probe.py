# -*- coding: utf-8 -*-
"""抖音上传页探查：登录态 OK 后看页面 DOM 结构（只读，不上传）。"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
UD = r"C:\Users\Administrator\AppData\Local\Temp\chrome_real_copy"
OUT = r"E:\AI\orca_workspaces\04_Promotion\04_Promotion_Main\04_00\发布工具"

with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(
        user_data_dir=UD, executable_path=CHROME, headless=False,
        args=["--no-first-run", "--no-default-browser-check",
              "--window-size=1440,960", "--window-position=100,60"],
        viewport={"width": 1400, "height": 900},
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.set_default_timeout(60000)
    page.goto("https://creator.douyin.com/creator-micro/content/upload",
              wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(6000)
    print("URL:", page.url)
    print("TITLE:", page.title())
    print("BODY:", page.inner_text("body")[:900].replace("\n", " | "))
    inputs = page.locator('input[type="file"]')
    print("FILE INPUTS:", inputs.count())
    for i in range(min(inputs.count(), 6)):
        el = inputs.nth(i)
        print("  input", i, "| accept:", el.get_attribute("accept"), "| class:", (el.get_attribute("class") or "")[:60])
    btns = page.locator("button")
    print("BUTTONS:", btns.count())
    for i in range(min(btns.count(), 25)):
        t = btns.nth(i).inner_text().strip().replace("\n", " ")
        if t:
            print("  btn", i, "|", t[:40])
    page.screenshot(path=OUT + r"\douyin_upload_page.png")
    print("SCREENSHOT saved")
    ctx.close()
