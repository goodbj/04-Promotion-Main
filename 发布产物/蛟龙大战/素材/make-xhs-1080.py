# -*- coding: utf-8 -*-
"""蛟龙大战 · 小红书专用竖版图（2026-12-31 04_00 新增）

小红书对「推广其他平台的内容」会限流，故此图把自带素材里所有站外引导字样全部拿掉：
  · 品牌条副标题「微信小游戏 · 免下载即点即玩」→「竖屏小游戏 · 3 分钟一局」
  · 删掉「电脑端还能用键盘 WASD + 空格开火」（提及其他平台）
  · 底部按钮「立即开玩」→「3 分钟一局」（纯玩法陈述，不引导跳转）
布局沿用 make-promo-1080.py 的 v2（一碰就懂），只换文案。
"""
import os
import importlib.util

from PIL import Image, ImageDraw  # noqa: F401  (保留，便于后续改字)

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "promo", os.path.join(HERE, "make-promo-1080.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def brand_bar(im):
    m.paste_logo(im, 150, 128, 156)
    m.text_l(im, 258, 104, "蛟龙大战", 82, m.GOLD, shadow=True)
    m.text_l(im, 262, 172, "竖屏小游戏 · 3 分钟一局", 32, m.CREAM, bold=False)


def build():
    im = m.make_bg(m.W, m.H)
    brand_bar(im)
    m.text_c(im, m.W // 2, 312, "一碰就懂", 140, m.GOLD, stroke=4,
             stroke_fill=(60, 34, 6))
    m.text_c(im, m.W // 2, 420, "点哪走哪，不用背规则", 48, m.CREAM,
             bold=False, shadow=False)
    m.paste_phone(im, m.shot("实机高清_01.png"), (70, 480, 450, 795), radius=30)
    m.paste_phone(im, m.shot("实机高清_02.png"), (560, 480, 450, 795), radius=30)
    m.chip(im, 295, 1352, "点路线 龙头自动寻路", 34)
    m.chip(im, 785, 1352, "吃星果 身体长一节", 34, fg=m.GOLD,
           bg=(40, 32, 8), border=m.GOLD)
    m.text_c(im, m.W // 2, 1468, "屏幕点一下 · 龙头自己走", 54, m.GOLD, stroke=1)
    m.text_c(im, m.W // 2, 1552, "支持左手 / 右手操作", 42, m.CREAM,
             bold=False, shadow=False)
    m.button(im, m.W // 2, 1700, "3 分钟一局")
    m.save(im, "蛟龙大战-小红书竖版图-1080x1920.jpg")


if __name__ == "__main__":
    build()
    print("DONE")
