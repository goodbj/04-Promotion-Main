# -*- coding: utf-8 -*-
"""抖音实发：系统 Chrome + 原创作者登录态。"""
import sys, time

UPLOAD = "https://creator.douyin.com/creator-micro/content/upload"
MANAGE = "https://creator.douyin.com/creator-micro/content/manage?enter_from=publish"


def run(page, args):
    page.goto(UPLOAD, wait_until="domcontentloaded", timeout=120000)
    page.wait_for_timeout(5000)
    print("URL:", page.url)
    print("TITLE:", page.title())
    print("TEXT:", page.inner_text("body")[:1500].replace("\n", " | "))
    inputs = page.locator('input[type="file"]')
    print("FILE_INPUTS:", inputs.count())
    print("DONE probe")

    if args.action == "upload":
        if "login" in page.url or "登录" in page.inner_text("body")[:300]:
            raise RuntimeError("抖音未登录，停在登录页")
        inputs.first.set_input_files(args.file)
        print("SET_FILE OK", args.file)
        page.wait_for_url("**/content/post/video*", timeout=180000)
        page.wait_for_timeout(3000)
        print("POST PAGE:", page.url)
        # 标题
        title_in = page.locator('input[placeholder*="填写作品标题"]')
        if title_in.count():
            title_in.first.fill(args.title)
            print("TITLE FILLED")
        else:
            print("TITLE INPUT NOT FOUND")
        # 正文
        body = page.locator('div[data-placeholder*="作品"] , .zone-container [contenteditable="true"]')
        if body.count() and args.desc:
            body.first.fill(args.desc)
            print("DESC FILLED")
        # 话题
        if args.tags:
            for tag in args.tags.split(","):
                tag = tag.strip().lstrip("#")
                if not tag:
                    continue
                try:
                    page.get_by_placeholder("添加话题").first.click(timeout=3000)
                    page.keyboard.type("#" + tag)
                    page.keyboard.press("Enter")
                except Exception as e:
                    print("TAG SKIP", tag, str(e)[:100])
        page.wait_for_timeout(2000)
        page.screenshot(path="E:/AI/orca_workspaces/04_Promotion/04_Promotion_Main/04_00/发布工具/douyin_before_publish.png")
        pub = page.get_by_role("button", name="发布")
        print("PUBLISH BUTTONS:", pub.count())
        if pub.count():
            pub.first.click()
        else:
            page.evaluate("""() => {
              const els=[...document.querySelectorAll('button,div,span')].filter(e=>e.textContent.trim()==='发布');
              if(els.length) els[els.length-1].click();
            }""")
        page.wait_for_timeout(8000)
        print("AFTER PUBLISH URL:", page.url)
        print("AFTER TEXT:", page.inner_text("body")[:1200].replace("\n", " | "))
        page.goto(MANAGE, wait_until="domcontentloaded", timeout=120000)
        page.wait_for_timeout(5000)
        print("MANAGE TEXT:", page.inner_text("body")[:2000].replace("\n", " | "))
        page.screenshot(path="E:/AI/orca_workspaces/04_Promotion/04_Promotion_Main/04_00/发布工具/douyin_manage.png")
