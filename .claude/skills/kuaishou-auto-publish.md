---
name: 快手无人值守登录发贴
description: 快手创作者中心（cp.kuaishou.com）通过已登录浏览器接管，实现登录态验活+自动发视频的完整流程。使用场景：需要快手登录、续期、发视频、采数据时调用。覆盖「接管已登录浏览器标签」全链条。
category: publishing
permalink: ai-memory/skills/kuaishou-auto-publish/skill
related: [[五平台无人值守发贴任务]]
related_autohub: true
---

# 快手无人值守登录发贴

> 平台：快手创作者中心（https://cp.kuaishou.com）
> 引擎：dreammis/social-auto-upload（09 侧装于 `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload`）
> 状态：2026-12-09 实发视频已跑通（11:57 发布成功，状态「已发布」）
> 关联任务：goodbj/AI_Memory#406

---

## 一、核心路径（背下来）

| 项 | 路径 |
|----|------|
| 引擎目录 | `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload` |
| Python | `.venv/Scripts/python.exe`（**不要用 `sau.exe`，uv trampoline 挂**） |
| CLI 入口 | `.venv/Scripts/python.exe sau_cli.py kuaishou <动作> --account creator` |
| cookie 真源 | `cookies/kuaishou_creator.json`（**sau 只读这里**） |
| 创作者后台 | `https://cp.kuaishou.com/profile` |
| 发布页 | `https://cp.kuaishou.com/article/publish/video?tabType=1` |
| 管理页 | `https://cp.kuaishou.com/article/manage/video?status=2&from=publish` |

---

## 二、登录：验活

```bash
cd E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload
.venv/Scripts/python.exe sau_cli.py kuaishou check --account creator
# 输出 valid = 能发；invalid = 登录态没过来
```

**关键坑**：`sau kuaishou check` 用独立浏览器 storage_state 校验，而快手登录态绑在活着的浏览器会话里。即使浏览器已登录、cookie 已导出，独立浏览器仍会报 `cookie 已失效（介绍页）`。**因此快手发视频的正路是直接接管已登录浏览器标签页，不用 sau 独立浏览器上传。**

首次登录：
- 用户打开 `https://cp.kuaishou.com/profile`，确认登录（扫码/密码/验证码）
- 或跑 `.venv/Scripts/python.exe sau_cli.py kuaishou login --account creator --headed`，扫二维码

---

## 三、发视频（正路：接管已登录浏览器）

**2026-12-09 实证**：接管用户已登录的 Chrome 标签页，上传、填描述、点发布，一气呵成。

操作步骤（magpie-browser）：

```python
# 1. 创作者后台 → 点「发布视频」（会开新标签到 publish/video?tabType=1）
click "发布视频"

# 2. 找隐藏的 <input type=file accept="video/*,.mp4,...">
#    可用 evaluate 给 input 加 id，或直接把文件传给「上传视频」按钮的 ref
upload [视频绝对路径] -> ref=上传视频按钮

# 3. 新手引导弹窗（1/4 作品信息）出现 → 点 Skip

# 4. 作品描述是 contenteditable div
#    selector: #work-description-edit 或 [contenteditable=true]._description_17g9x_24
type "猫鼠大战！这猫怎么这么横" -> ref=描述区

# 5. 等上传完成（预览作品出现、进度条消失）

# 6. 点「发布」按钮
#    DOM: div._button-primary_3a3lq_60 > div (text=发布)
#    用 evaluate 精确 click 文本为「发布」的 div

# 7. 等跳转 article/manage/video?status=2&from=publish
#    管理页出现「共1个作品 / 标题 / 已发布 / 时间」= 发布成功
```

实发实证（2026-12-09 11:57）：

素材：`G:/SD/ComfyUI/ComfyUI_windows_portable/ComfyUI/output/T8_Director/a4f0279d/82fb2611_00001_.mp4`
描述：`猫鼠大战！这猫怎么这么横`
发布后页面：`https://cp.kuaishou.com/article/manage/video?status=2&from=publish`

管理页确证：
```
共1个作品
猫鼠大战！这猫怎么这么横
已发布
2026-12-09 11:57
```

**结论**：横版视频快手能发；接管已登录浏览器标签页是可行路径；点发布后跳回管理页、作品显示「已发布」= 发布成功。

---

## 四、坑与解法（血泪，条条实测）

### 坑 1：`sau kuaishou check` 假阴性
- 现象：浏览器里快手确实已登录（后台显示账号名），导出 cookie 写进 `kuaishou_creator.json`，`sau check` 仍报 `cookie 已失效（介绍页）`。
- 根因：`cookie_auth` 起独立浏览器为新 context，只带 storage_state，快手的会话票不跟着走，看到的是未登录介绍页。
- 解法：不依赖 sau 独立浏览器；直接接管已登录浏览器标签页发布。

### 坑 2：`sau kuaishou login --headed` 扫码超时
- 现象：起登录后二维码弹出来了，但 5 分钟内没扫完 → `等待快手扫码登录超时`。
- 解法：二维码窗口有限，扫要快；或直接走已登录浏览器标签页绕过。

### 坑 3：上传按钮点下去 NO_EFFECT
- 现象：点「上传视频」按钮，页面没反应。
- 根因：真控件是隐藏的 `<input type=file style="display:none">`，按钮只是代理。
- 解法：直接把文件 upload 给按钮 ref（magpie-browser 能落到内部 input），或先 evaluate 给 `input[type=file]` 加 id 再 upload。

### 坑 4：新手引导弹窗挡路
- 现象：文件传上去后弹「1/4 作品信息」引导层。
- 解法：点 `Skip` 跳过，不影响发布。

### 坑 5：「发布」不是 button 元素
- 现象：snapshot 里「发布」是 text，不是 button，普通 click ref 点到旁边的图片。
- 解法：evaluate 找 `textContent.trim()==='发布'` 的叶子 div，`el.click()` 精确触发。

### 坑 6：`sau.exe` 挂
- 现象：`.venv/Scripts/sau.exe --help` → `uv trampoline failed to canonicalize script path`。
- 解法：永远用 `.venv/Scripts/python.exe sau_cli.py ...`。

---

## 五、验收命令

```bash
# 登录态（sau 校验有假阴性，仅作参考）
.venv/Scripts/python.exe sau_cli.py kuaishou check --account creator

# 权威验收：浏览器内容管理页
# https://cp.kuaishou.com/article/manage/video
# 作品出现、状态「已发布」= 发布成功
```

---

## 六、Relations

- 关联任务：goodbj/AI_Memory#406（五平台无人值守登录发贴技能沉淀）
- 引擎：`goodbj/09_social-auto-upload`（MIT，dreammis fork）
- 兄弟技能：视频号 `shipinhao-auto-publish`（commit a80e057）；抖音 `douyin-auto-publish`（commit 7da8b19）；B站/小红书 auto-publish（待建）
