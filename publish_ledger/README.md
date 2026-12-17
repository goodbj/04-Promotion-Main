# 发布账本 —— 自动查重，根治「发重了」

老泡儿 2026-12-18 拍板：本地建发布记录库，发布前自动查重、发布后自动记账、库自己维护，不用人肉核、不用老找老泡儿要链接。

## 它在哪儿

```
cowboy_9x9/publish_ledger/
├── publish_ledger.py   # 账本核心：算指纹/查重/记账/自维护
├── publish_gate.py     # 发布闸：查重→发布→记账 一条龙
├── ledger.json         # 发布记录数据库（就这儿，纯 JSON）
├── backups/            # 自动备份（留最近10份）
└── README.md           # 本说明
```

## 核心原理

- **视频指纹 = SHA256**：改文件名不算新片，内容变才算。实测 `vertical.mp4` 和「竖版9x16_完整.mp4」指纹一模一样，改名骗不过它。
- **一稿多投不算重**：同一视频发抖音、小红书、视频号、B站是正常操作。查重的铁律是「**同一平台 + 同指纹/同标题**」才算重复。
- **幂等**：同一条记两遍自动合并，不会堆垃圾数据。
- **零依赖零风控**：纯 Python 标准库，不联网、不碰登录态、不触发平台风控。

## 发布标准流程（04 广告部照这个走）

### 第一步：发布前查重
```bash
cd E:/AI/orca_workspaces/99_PromoVideo/cowboy_9x9/publish_ledger
python publish_gate.py "../03_final/vertical.mp4" "视频号" --title "陪娃玩枪战小游戏背乘法口诀"
```
- 输出 `⛔ 重复` + 退出码 2 → **别发**，账本里已经有这条了，看 hits 知道哪天发的
- 输出 `✅ 没发过` + 退出码 0 → 去平台正常发布

### 第二步：发布后记账
```bash
python publish_gate.py "../03_final/vertical.mp4" "视频号" --title "陪娃玩枪战小游戏背乘法口诀" --url "发布链接"
```
自动记一笔：平台、标题、指纹、链接、时间。下次再发同平台同片就会被拦。

## 账本直接命令（更多玩法）

```bash
python publish_ledger.py hash   <视频>                      # 只看指纹
python publish_ledger.py check  <视频> <平台> [--title 标题]  # 查重（重复码2）
python publish_ledger.py mark   <视频> <平台> [--title] [--url] [--note]  # 记账（幂等）
python publish_ledger.py list   [--platform 平台]            # 列出记录
python publish_ledger.py export [--out 文件.json]            # 导出（备份/迁移）
python publish_ledger.py import <文件.json>                  # 导入合并（幂等）
python publish_ledger.py doctor                              # 自维护：去重+校验文件+修坏数据
```

## 当前账本状态（2026-12-18 初始化）

| 平台 | 视频 | 状态 | 备注 |
|---|---|---|---|
| 抖音 | 完整竖版 | ✅ 已发 | 旧裁切版已删 |
| 小红书 | 完整竖版 | ✅ 已发 | 查号台，老泡儿手动发 |
| 视频号 | 竖版草稿已备 | ⏳ 未确认发 | 草稿在发布页，原创已勾 |
| B站 | 横版母版草稿已备 | ⏳ 未确认发 | 草稿在发布页，填好了 |

> 视频号/B站没确认发，所以**没记进已发账本**。发之前先跑 publish_gate 查重（会放行），发完带 --url 记账。

## 接入自动化

`check` 命令退出码 2 = 重复，可直接进 CI / 发布脚本做硬闸：
```bash
python publish_gate.py "视频" "平台" --title "标题" && echo "可发" || echo "重复，停"
```

## 谁维护

- 执行/维护：**04 广告部**（发稿是他们的本职）
- 00_01：只管协调分派，不下场发稿
