# -*- coding: utf-8 -*-
"""发布闸 (publish_gate) —— 发布流程的标准动作：查重 → 发布 → 记账。

把「别发重」这件事焊进流程，人不用记、不用手动核。
用法（在 publish_ledger 目录跑）：
    python publish_gate.py <视频文件> <平台> --title "标题" [--url 发布后链接]

逻辑：
  1. 发布前自动 check：重复 → 红牌退出(码2)，明确告诉你哪条已发过，绝不再点发布
  2. 没重复 → 打印「✅ 可发布」+ 指纹，此时去平台点发布
  3. 发布完带 --url 再跑一次 → 自动 mark 记账（幂等）

设计给 04 广告部跑发布流程用；00_01 只协调分派不下场。
"""
import os, sys, subprocess, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER_TOOL = os.path.join(HERE, "publish_ledger.py")


def run_ledger(args):
    return subprocess.run([sys.executable, LEDGER_TOOL] + args,
                          cwd=HERE, capture_output=True, text=True)


def main():
    p = argparse.ArgumentParser(description="发布闸：查重 → (人发布) → 记账")
    p.add_argument("file")
    p.add_argument("platform")
    p.add_argument("--title")
    p.add_argument("--url", help="发布成功后填，填了就走记账模式")
    p.add_argument("--note")
    args = p.parse_args()

    file_arg = os.path.abspath(args.file)

    # 带 url = 发布后记账模式
    if args.url:
        cmd = ["mark", file_arg, args.platform, "--url", args.url]
        if args.title:
            cmd += ["--title", args.title]
        if args.note:
            cmd += ["--note", args.note]
        r = run_ledger(cmd)
        print("[发布闸] 已记账：")
        print(r.stdout.strip())
        return r.returncode

    # 发布前查重模式
    cmd = ["check", file_arg, args.platform]
    if args.title:
        cmd += ["--title", args.title]
    r = run_ledger(cmd)
    if r.returncode == 2:
        print("[发布闸] ⛔ 重复！已在账本里，别再发第二遍：")
        print(r.stdout.strip())
        return 2
    if r.returncode != 0:
        print("[发布闸] ❌ 查重出错：", r.stderr.strip(), file=sys.stderr)
        return r.returncode

    print("[发布闸] ✅ 没发过，可以发布：")
    print(r.stdout.strip())
    print("\n发布成功后，带 --url 再跑本命令记账：")
    print(f'  python publish_gate.py "{args.file}" "{args.platform}" --title "{args.title or ""}" --url "发布链接"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
