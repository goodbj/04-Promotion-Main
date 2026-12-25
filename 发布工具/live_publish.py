# -*- coding: utf-8 -*-
"""用系统 Chrome 真身 + 复制的登录态 profile 接管平台后台，实发视频。

红线：
- 不碰 chrome-devtools 隔离实例；用系统 chrome.exe + 原创作者登录态复制品
- 不发付费广告、不碰资金、不代登录
- 发前必须过 publish_gate.py 查重
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from patchright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRC_PROFILE = Path(r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data")
WORK_PROFILE = Path(r"E:\AI\orca_workspaces\09_YouPick\09_social-auto-upload\youpick_workflow\data\chrome_profile_04_live")


def prepare_profile():
    """复制一份 Cookie 库到独立 profile（注意 Chrome 159 App-Bound v20 绑定真身，复制品无法解密）。
    真发必须先由老泡儿在现役浏览器完成登录，或装上 Magpie Browser 扩展接管现役标签。"""
    target = WORK_PROFILE / "Default" / "Network"
    target.mkdir(parents=True, exist_ok=True)
    src_cookies = SRC_PROFILE / "Default" / "Network" / "Cookies"
    dst_cookies = target / "Cookies"
    shutil.copy2(src_cookies, dst_cookies)
    src_ls = SRC_PROFILE / "Local State"
    if src_ls.exists():
        shutil.copy2(src_ls, WORK_PROFILE / "Local State")
    pref = SRC_PROFILE / "Default" / "Preferences"
    if pref.exists():
        (WORK_PROFILE / "Default" / "Preferences").write_bytes(pref.read_bytes())
    return dst_cookies


def launch(pw):
    return pw.chromium.launch_persistent_context(
        user_data_dir=str(WORK_PROFILE),
        executable_path=CHROME_EXE,
        headless=False,
        args=["--no-first-run", "--no-default-browser-check", "--disable-extensions",
              "--window-size=1440,960", "--window-position=100,60"],
        viewport={"width": 1400, "height": 900},
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("platform")
    p.add_argument("action", choices=["probe", "upload"])
    p.add_argument("--file")
    p.add_argument("--title")
    p.add_argument("--desc")
    p.add_argument("--tags")
    p.add_argument("--short-title")
    p.add_argument("--url")
    args = p.parse_args()

    prepare_profile()
    with sync_playwright() as pw:
        ctx = launch(pw)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(60000)
        try:
            sys.path.insert(0, str(Path(__file__).parent.resolve()))
            if args.platform == "douyin":
                import platform_douyin as mod
            elif args.platform == "bilibili":
                import platform_bilibili as mod
            elif args.platform == "xiaohongshu":
                import platform_xiaohongshu as mod
            elif args.platform == "kuaishou":
                import platform_kuaishou as mod
            elif args.platform == "shipinhao":
                import platform_shipinhao as mod
            else:
                raise ValueError(args.platform)
            mod.run(page, args)
        finally:
            ctx.close()


if __name__ == "__main__":
    main()
