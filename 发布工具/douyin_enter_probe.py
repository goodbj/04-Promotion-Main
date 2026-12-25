# -*- coding: utf-8 -*-
"""抖音：从落地页点「作品发布及管理」进入创作中心，看真实发布页。"""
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
    print("URL1:", page.url)
    # 点「作品发布及管理」
    try:
        page.get_by_role("button", name="作品发布及管理").first.click(timeout=8000)
        print("clicked 作品发布及管理")
    except Exception as e:
        print("click err", str(e)[:120])
    page.wait_for_timeout(6000)
    print("URL2:", page.url)
    print("TITLE2:", page.title())
    print("BODY2:", page.inner_text("body")[:600].replace("\n", " | "))
    inputs = page.locator('input[type="file"]')
    print("FILE INPUTS:", inputs.count())
    page.screenshot(path=OUT + r"\douyin_after_click.png")
    # 也试试直接进 upload 路径等更久
    page.goto("https://creator.douyin.com/creator-micro/content/upload", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(9000)
    print("URL3:", page.url)
    print("TITLE3:", page.title())
    print("BODY3:", page.inner_text("body")[:600].replace("\n", " | "))
    print("FILE INPUTS3:", page.locator('input[type="file"]').count())
    page.screenshot(path=OUT + r"\douyin_upload_again.png")
    ctx.close()
