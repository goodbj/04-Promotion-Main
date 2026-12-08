---
name: 抖音无人值守登录发贴
description: 抖音创作者中心（creator.douyin.com）通过 social-auto-upload 或已登录浏览器接管，实现登录态验活+自动发视频的完整流程。使用场景：需要抖音登录、续期、发视频、采数据时调用。覆盖「已登录浏览器接管」全链条。
category: publishing
permalink: ai-memory/skills/douyin-auto-publish/skill
related: [[五平台无人值守发贴任务]]
related_autohub: true
---

# 抖音无人值守登录发贴

> 平台：抖音创作者中心（https://creator.douyin.com）
> 引擎：dreammis/social-auto-upload（09 侧装于 `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload`）
> 状态：2026-12-09 登录态验活通过（`sau douyin check` = `valid`）；**实发视频已跑通**（2026-12-09 03:24 发布成功，状态「审核中」）
> 关联任务：goodbj/AI_Memory#406

---

## 一、核心路径（背下来）

| 项 | 路径 |
|----|------|
| 引擎目录 | `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload` |
| Python | `.venv/Scripts/python.exe`（**不要用 `sau.exe`，uv trampoline 挂**） |
| CLI 入口 | `.venv/Scripts/python.exe sau_cli.py douyin <动作> --account creator` |
| cookie 真源 | `cookies/douyin_creator.json`（**sau 只读这里**） |
| 登录脚本 | 抖音**不适用**独立浏览器扫码续命（见下「踩过的坑」） |
| 验活命令 | `.venv/Scripts/python.exe sau_cli.py douyin check --account creator` |

---

## 二、登录：一条命令验活

```bash
cd E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload
.venv/Scripts/python.exe sau_cli.py douyin check --account creator
# 输出 valid = 能发；invalid = 走下面「续命流程」
```

**续命流程（2026-12-09 已跑通，不再需要二维码）：**

1. 老泡儿日常 Chrome 已登录抖音，免扫码。
2. cookie 由「接管已登录浏览器标签页」导出：从活动标签抓 `document.cookie`，写入 `cookies/douyin_creator.json`（50 条左右，含 `bd_ticket_guard_ticket`、`login_time`、`passport_assist_user` 等关键项）。
3. `sau douyin check --account creator` 输出 `valid`。

---

## 三、发视频（正路：接管已登录浏览器）

**2026-12-09 实证**：抖音**不能**用 sau 起独立浏览器上传，登录态绑在活着的浏览器会话里，拷 profile / 导出 storage_state 到独立浏览器都会被判「用户未登录」，上传页照样给登录框。**正路是直接接管老泡儿已登录的 Chrome 标签页**，用浏览器自动化完成上传、填表、点发布。

操作命令（magpie-browser 接管活动标签）：

```python
# 1. 打开上传页（在已登录的浏览器标签中）
navigate https://creator.douyin.com/creator-micro/content/upload

# 2. 把视频文件传给「选择文件」输入框（ref=e47 或对应元素）
upload [视频绝对路径]

# 3. 等上传完成（页面跳转 content/post/video），填标题、简介、话题
# 标题输入框：placeholder="填写作品标题..."
# 正文区：contenteditable zone-container
# 话题：#添加话题

# 4. 点「发布」按钮（ref=e63），等「正在发布」→ 跳回 content/manage

# 5. 内容管理列表确认：作品出现，状态「审核中」= 发布成功
```

实发实证（2026-12-09 03:24）：

素材：`G:/SD/ComfyUI/ComfyUI_windows_portable/ComfyUI/output/T8_Director/a4f0279d/82fb2611_00001_.mp4`（猫鼠打架，800×448 横版，带音轨）
文案：标题「猫鼠大战！这猫怎么这么横」/ 短标题（未单独填）/ 话题（抖音平台自动推荐）/ AI 声明自动勾选
发布页：`https://creator.douyin.com/creator-micro/content/post/video?enter_from=publish_page`
列表页：`https://creator.douyin.com/creator-micro/content/manage?enter_from=publish`

日志节点（页面可见）：
```
03:24 点击「发布」按钮，页面显示「正在发布」
03:24 跳回 content/manage，作品列表新增：
  猫鼠大战！这猫怎么这么横  00:04  审核中  2026年12月09日 03:24
```
**结论**：抖音横版视频能发；接管已登录浏览器标签页是可行路径；状态「审核中」= 已发布，等审核通过即可对外可见。

---

## 四、坑与解法（血泪，条条实测）

### 坑 1：sau 独立浏览器不能用于抖音上传
- 现象：`sau douyin upload-video --headed` 打开独立浏览器，上传页找不到 `input type=file`，卡超时；`sau check` 虽然 `valid`，但上传页照样显示登录框。
- 根因：抖音登录态绑在活着的浏览器实例/会话，拷 profile / 导出 storage_state 到独立浏览器都会丢失 HttpOnly 关键票（`bd_ticket_guard_ticket`、`login_time`、`passport_assist_user`），独立浏览器被判「用户未登录」。
- 解法：放弃独立浏览器，直接**接管老泡儿已登录 Chrome 标签页**，用浏览器自动化完成上传、填表、点发布。

### 坑 2：`sau.exe` 挂
- 现象：`.venv/Scripts/sau.exe --help` → `uv trampoline failed to canonicalize script path`。
- 解法：永远用 `.venv/Scripts/python.exe sau_cli.py ...`。

### 坑 3：多 python 进程抢 Chrome profile
- 现象：新脚本 exit 127，一行日志都没有。
- 解法：开跑前 PowerShell 按路径筛 `Get-Process python | Where-Object { $_.Path -like '*09_social-auto-upload*' } | Stop-Process -Force`。

### 坑 4：网络慢导致页面加载慢
- 现象：patchright chromium 不继承系统代理，国内平台加载慢，默认 30s goto 必超时。
- 解法：关键 goto 传 `timeout=120000`；网络慢就等，不是代理坏了。

### 坑 5：发布设置不要误触「定时发布」
- 现象：默认「立即发布」已勾选，若误选「定时发布」视频不会立刻出门。
- 解法：点发布前确认「立即发布」处于 checked 状态。

---

## 五、验收命令

```bash
.venv/Scripts/python.exe sau_cli.py douyin check --account creator
# 必须输出 valid
```

内容管理列表确认：作品出现，状态「审核中」，即发布成功。

---

## 六、Relations

- 关联任务：goodbj/AI_Memory#406（五平台无人值守登录发贴技能沉淀）
- 引擎：`goodbj/09_social-auto-upload`（MIT，dreammis fork）
- 兄弟技能：视频号 `shipinhao-auto-publish`（已提交 commit a80e057）；快手/B站/小红书 auto-publish（待建）
