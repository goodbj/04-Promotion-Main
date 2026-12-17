# -*- coding: utf-8 -*-
"""发布账本 (publish ledger) —— 本地发布记录数据库，专治「发重了」。

一道闸：发布前先查重（平台 + 视频指纹/标题），发过了就红牌拦下；
发布后记一笔，自动维护、幂等、可导出。

账本文件：ledger.json（就放本目录，跟脚本一块儿）
用法：
    python publish_ledger.py hash   <视频文件>            # 算视频 SHA256 指纹
    python publish_ledger.py check  <视频文件> <平台> [--title 标题]  # 发布前查重
    python publish_ledger.py mark   <视频文件> <平台> [--title 标题] [--url 链接] [--note 备注]  # 发布后记账
    python publish_ledger.py list   [--platform 平台]      # 列出记录
    python publish_ledger.py export [--out 导出.json]      # 导出账本
    python publish_ledger.py import <导出.json>            # 导入并合并（幂等）
    python publish_ledger.py doctor                        # 自维护：去重+校验文件+修坏数据

设计原则：
- 指纹用 SHA256（内容变即新片，改文件名不算新片）
- 幂等：同一「平台+指纹」只记一条，mark 两次自动合并
- 查重双保险：指纹命中 或 (平台+标题) 命中，都算重复
- 零依赖：纯 Python 标准库，不联网、不碰登录态、不触发平台风控
"""
import os, sys, json, hashlib, argparse, shutil
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "ledger.json")
BAK_DIR = os.path.join(HERE, "backups")
CHUNK = 1024 * 1024  # 1MB，大视频流式算哈希不占内存


def _now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _load():
    if not os.path.exists(LEDGER):
        return {"version": 1, "updated_at": _now(), "records": []}
    with open(LEDGER, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or "records" not in data:
        raise RuntimeError("账本格式坏了，跑 `python publish_ledger.py doctor` 修")
    return data


def _save(data, backup=True):
    data["updated_at"] = _now()
    if backup and os.path.exists(LEDGER):
        os.makedirs(BAK_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(LEDGER, os.path.join(BAK_DIR, f"ledger_{stamp}.json"))
        # 只留最近 10 份备份，自动维护
        baks = sorted(os.listdir(BAK_DIR))
        for old in baks[:-10]:
            try:
                os.remove(os.path.join(BAK_DIR, old))
            except OSError:
                pass
    tmp = LEDGER + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, LEDGER)


def sha256(path):
    """流式算文件 SHA256 —— 视频指纹。"""
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _norm_title(t):
    """标题归一化：去空白、统一大小写，用于查重不纠结标点空格。"""
    return "".join((t or "").split()).lower()


def find_duplicates(data, fp=None, platform=None, title=None):
    """返回命中的重复记录列表。

    重复 = 同一平台 + (指纹相同 或 标题相同)。
    同一视频发到不同平台属于「一稿多投」，是正常操作，不算重复。
    """
    hits = []
    nt = _norm_title(title)
    for r in data["records"]:
        # 平台是查重的前置条件：没给平台就无从判重，直接跳过
        if not platform or r.get("platform") != platform:
            continue
        if fp and r.get("sha256") == fp:
            hits.append((r, "同平台+指纹相同"))
            continue
        if nt and _norm_title(r.get("title")) == nt:
            hits.append((r, "同平台+标题相同"))
    return hits


def cmd_hash(args):
    fp = sha256(args.file)
    size = os.path.getsize(os.path.abspath(args.file))
    print(json.dumps({"file": os.path.abspath(args.file), "sha256": fp, "size": size},
                     ensure_ascii=False, indent=2))


def cmd_check(args):
    fp = sha256(args.file)
    data = _load()
    hits = find_duplicates(data, fp=fp, platform=args.platform, title=args.title)
    result = {
        "file": os.path.abspath(args.file),
        "sha256": fp,
        "platform": args.platform,
        "title": args.title,
        "duplicated": len(hits) > 0,
        "hits": [{"reason": why, "platform": r.get("platform"), "title": r.get("title"),
                  "url": r.get("url"), "published_at": r.get("published_at")} for r, why in hits],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # 退出码：0=没发过可发；2=发过了别发（方便脚本 if 判断）
    return 2 if hits else 0


def cmd_mark(args):
    fp = sha256(args.file)
    data = _load()
    dup = find_duplicates(data, fp=fp, platform=args.platform, title=args.title)
    if dup and not args.force:
        # 幂等：同一条已存在 → 合并更新（补链接），不当新记录
        r = dup[0][0]
        if args.url:
            r["url"] = args.url
        if args.note:
            r["note"] = args.note
        if args.title and not r.get("title"):
            r["title"] = args.title
        r["updated_at"] = _now()
        _save(data)
        print(json.dumps({"status": "merged", "reason": "已存在，幂等合并未新增", "record": r},
                         ensure_ascii=False, indent=2))
        return 0
    rec = {
        "id": fp[:12] + "_" + (args.platform or "unknown"),
        "sha256": fp,
        "file": os.path.abspath(args.file),
        "filename": os.path.basename(args.file),
        "platform": args.platform,
        "title": args.title,
        "url": args.url,
        "note": args.note,
        "published_at": args.published_at or _now(),
        "created_at": _now(),
    }
    data["records"].append(rec)
    _save(data)
    print(json.dumps({"status": "added", "record": rec}, ensure_ascii=False, indent=2))
    return 0


def cmd_list(args):
    data = _load()
    recs = data["records"]
    if args.platform:
        recs = [r for r in recs if r.get("platform") == args.platform]
    print(json.dumps({"total": len(recs), "records": recs}, ensure_ascii=False, indent=2))
    return 0


def cmd_export(args):
    data = _load()
    out = args.out or os.path.join(HERE, "export.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(json.dumps({"exported": out, "records": len(data["records"])}, ensure_ascii=False, indent=2))
    return 0


def cmd_import(args):
    with open(args.file, "r", encoding="utf-8") as f:
        incoming = json.load(f)
    data = _load()
    before = len(data["records"])
    known = {(r.get("sha256"), r.get("platform")) for r in data["records"]}
    added = 0
    for r in incoming.get("records", []):
        key = (r.get("sha256"), r.get("platform"))
        if key in known:
            continue
        data["records"].append(r)
        known.add(key)
        added += 1
    _save(data)
    print(json.dumps({"before": before, "added": added, "after": len(data["records"])},
                     ensure_ascii=False, indent=2))
    return 0


def cmd_doctor(args):
    """自维护：去重、补缺字段、校验文件是否还在、清坏记录。"""
    data = _load()
    recs = data["records"]
    seen, dedup = set(), []
    fixed_dup = 0
    for r in recs:
        # 去重键必须含 platform：同一视频发多平台是正常的一稿多投
        key = (r.get("sha256"), r.get("platform"), _norm_title(r.get("title")))
        if key in seen:
            fixed_dup += 1
            continue
        seen.add(key)
        dedup.append(r)
    missing = []
    for r in dedup:
        p = r.get("file")
        if p and not os.path.isfile(p):
            r["file_missing"] = True
            missing.append(r.get("filename") or p)
        for k in ("platform", "sha256", "published_at"):
            r.setdefault(k, None)
    data["records"] = dedup
    _save(data)
    print(json.dumps({"status": "ok", "records": len(dedup), "duplicates_removed": fixed_dup,
                      "files_missing": missing}, ensure_ascii=False, indent=2))
    return 0


def main():
    p = argparse.ArgumentParser(description="本地发布账本 —— 发布前查重、发布后记账、自动维护")
    sub = p.add_subparsers(dest="cmd", required=True)

    x = sub.add_parser("hash", help="算视频 SHA256 指纹")
    x.add_argument("file")
    x.set_defaults(func=cmd_hash)

    x = sub.add_parser("check", help="发布前查重（重复退出码=2）")
    x.add_argument("file")
    x.add_argument("platform")
    x.add_argument("--title")
    x.set_defaults(func=cmd_check)

    x = sub.add_parser("mark", help="发布后记账（幂等）")
    x.add_argument("file")
    x.add_argument("platform")
    x.add_argument("--title")
    x.add_argument("--url")
    x.add_argument("--note")
    x.add_argument("--published-at")
    x.add_argument("--force", action="store_true", help="重复时强制新增一条")
    x.set_defaults(func=cmd_mark)

    x = sub.add_parser("list", help="列出记录")
    x.add_argument("--platform")
    x.set_defaults(func=cmd_list)

    x = sub.add_parser("export", help="导出账本")
    x.add_argument("--out")
    x.set_defaults(func=cmd_export)

    x = sub.add_parser("import", help="导入并合并且幂等")
    x.add_argument("file")
    x.set_defaults(func=cmd_import)

    x = sub.add_parser("doctor", help="自维护：去重+校验文件+修坏数据")
    x.set_defaults(func=cmd_doctor)

    args = p.parse_args()
    try:
        rc = args.func(args)
        return rc or 0
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
