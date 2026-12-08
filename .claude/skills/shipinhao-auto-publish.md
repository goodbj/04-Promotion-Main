---
name: 视频号无人值守登录发贴
description: 微信视频号（channels.weixin.qq.com）通过 social-auto-upload 实现快捷登录+自动发视频的完整流程。使用场景：需要视频号登录、续期、发视频、采数据时调用。覆盖 PC 微信「微信快捷登录」+看门狗点「允许」全链条。
category: publishing
permalink: ai-memory/skills/shipinhao-auto-publish/skill
related: [[五平台无人值守发贴任务]]
related_autohub: true
---

# 视频号无人值守登录发贴

> 平台：微信视频号（channels.weixin.qq.com）
> 引擎：dreammis/social-auto-upload（09 侧装于 `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload`）
> 状态：2026-12-09 登录态 + 实发视频**全链路跑通**（`sau tencent check` = `valid`；`upload-video` 发布成功）
> 关联任务：goodbj/AI_Memory#406

---

## 一、核心路径（背下来）

| 项 | 路径 |
|---|---|
| 引擎目录 | `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload` |
| Python | `.venv/Scripts/python.exe`（**不要用 `sau.exe`，uv trampoline 挂**） |
| CLI 入口 | `.venv/Scripts/python.exe sau_cli.py tencent <动作> --account creator` |
| cookie 真源 | `cookies/tencent_creator.json`（**sau 只读这里**，别写到 `data/logs/`） |
| Chrome profile | `youpick_workflow/data/chrome_profile_tencent`（1.6G，已归并，老 `cookies/chrome_profile_tencent` 不再存在） |
| 登录脚本 | `probe_quick_login_v4.py`（微信快捷登录 + 系统允许弹窗看门狗） |
| 会话导出 | `extract_session.py`（从已登录 profile 导 storage_state 到 cookie 真源） |

---

## 二、登录：一条命令验活

```bash
cd E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload
.venv/Scripts/python.exe sau_cli.py tencent check --account creator
# 输出 valid = 能发；invalid = 走下面「续命流程」
```

---

## 三、续命流程（cookie 失效时，全程无人值守）

**前置条件：PC 版微信已登录**（这是「微信快捷登录」按钮出现的前提，用户负责登录一次微信）。

### ⚡ 快链（5 步）

```bash
cd E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload

# 1. 清残留：多个 sau python 进程抢同一个 profile 会挂（exit 127）
#    PowerShell: Get-Process python | Where-Object { $_.Path -like '*09_social-auto-upload*' } | Stop-Process -Force

# 2. 起快捷登录（后台）
.venv/Scripts/python.exe probe_quick_login_v4.py > logs/quick_login_v4_$(date).log 2>&1

# 3. 脚本自动：等按钮 → 精确 selector 点击 → 看门狗点「允许」→ 跳 platform
#    日志标志：找到 button.js_quick_login_btn.qlogin-btn / ⚡ 闪电点击 / WATCHDOG CLICKED

# 4. 确认页面已到 platform 后，杀掉 v4 进程（它故意挂住不关浏览器）

# 5. 导出会话到 sau 真源 + 验证
.venv/Scripts/python.exe extract_session.py
.venv/Scripts/python.exe sau_cli.py tencent check --account creator   # 必须 valid
```

### 关键 selector（老泡儿 2026-12-09 给的页面特征码）

```html
<button class="weui-btn weui-btn_primary js_quick_login_btn qlogin_btn" type="button">微信快捷登录</button>
```

脚本里用 `button.js_quick_login_btn.qlogin_btn` **精确匹配**，别用模糊文字匹配。

---

## 四、坑与解法（血泪，条条实测）

### 坑 1：`tencent_uploader/main.py` profile 路径焊死老路
- 现象：`tencent_session_refresh()` 里 `if not TENCENT_PROFILE_DIR.exists(): return False`，免扫码续命静默失败。
- 根因：profile 11-14 归并到 `youpick_workflow/data/`，但代码常量没跟着搬。
- 解法：改成新路径优先、旧路径兜底（已修，`_TENCENT_PROFILE_CANDIDATES`）。

### 坑 2：`probe_quick_login_v4.py` 落盘落错地方
- 现象：趟通了但 `sau check` 还是 invalid。
- 根因：v4 原来写到 `youpick_workflow/data/logs/tencent_creator.json`，sau 根本不读那。
- 解法：改到 `cookies/tencent_creator.json`（已修）。

### 坑 3：看门狗误点 Orca 按钮
- 现象：看门狗命中了 Orca 窗口一个带「允许」字样的项目操作按钮（`…创建新工作树`），把微信弹窗截胡了。
- 解法：看门狗收紧——只认微信进程（Weixin/WeChat/WeChatAppEx）或标题含微信/授权/登录的窗口；按钮文字 ≤12 字纯授权词（已修）。

### 坑 4：「允许」弹窗一闪而过/抓不到
- 现象：DOM click 后 90 秒没跳转，看门狗没命中。
- 根因：微信自绘控件，UIAutomation 有时抓不到按钮名；且授权请求是短窗口，中间不能有任何等待。
- 解法：**闪电版**——找到按钮立刻 DOM click，中间零 sleep；看门狗先起再点；按钮精确 selector。

### 坑 5：脚本「90s 内没跳出登录页」但实际登录成功了
- 现象：日志写 `免扫码登录成功? False`，但屏幕显示已到 platform、账号已登录。
- 根因：判定阶段走完了，用户/看门狗才点掉弹窗，脚本没二次判定。
- 解法：页面已到 platform 后，别信脚本 False——直接杀 v4 进程，跑 `extract_session.py` 导出会话，`sau check` 验活。

### 坑 6：`sau.exe` 挂
- 现象：`.venv/Scripts/sau.exe --help` → `uv trampoline failed to canonicalize script path`。
- 解法：永远用 `.venv/Scripts/python.exe sau_cli.py ...`。

### 坑 7：网络慢导致 goto 超时
- 现象：`Page.goto Timeout 30000ms`；curl 却 http=200。
- 根因：patchright chromium 不继承系统代理（conf.py:9 注释承认）；国内平台加载慢。
- 解法：别用默认 30s——关键 goto 传 `timeout=120000`；网络慢就等，不是代理坏了。

### 坑 8：多个 python 进程抢 profile
- 现象：新脚本 exit 127，一行日志都没有。
- 根因：旧 v4 进程挂住不关浏览器（`await asyncio.Event().wait()`），profile 被锁。
- 解法：开跑前 PowerShell 按路径筛 `Get-Process python | Where-Object { $_.Path -like '*09_social-auto-upload*' } | Stop-Process -Force`。

---

## 五、发视频

```bash
cd E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload
.venv/Scripts/python.exe sau_cli.py tencent upload-video \
  --account creator \
  --file "绝对路径/视频.mp4" \
  --title "标题（≤30字）" \
  --desc "正文" \
  --tags "标签1,标签2,标签3" \
  --short-title "短标题（≤16字无标点）" \
  --thumbnail "3:4封面.png" \
  --thumbnail-landscape "4:3封面.png"
```

**红线**：发视频是外发动作，每次实发前报备老泡儿；低频、人工接管，禁批量刷发（09 half-auto 合规）。

### 实发实证（2026-12-09）

素材：`G:/SD/ComfyUI/.../82fb2611_00001_.mp4`（猫鼠打架，800×448 横版，带音轨）
文案：标题「猫鼠大战！这猫怎么这么横」/ 短标题「猫鼠大战谁赢」/ 5 标签 / AI 声明自动勾选

日志节点（`logs/tencent.log`）：
```
00:59:04 开始搬运视频
00:59:05 视频文件已被上传区接收
00:59:06 成功添加 hashtag: 5 / desc: 41
00:59:21 视频上传完毕（慢网 ~14s）
00:59:23 视频标注已选择：含AI生成内容
00:59:23 短标题已填写（7字）
00:59:32 视频发布成功（按钮已消失）
00:59:32 cookie 更新完毕
```
**结论**：横版视频视频号能发；从 check valid 到发布成功约 3 分钟（慢网）。

---

## 六、验收命令

```bash
.venv/Scripts/python.exe sau_cli.py tencent check --account creator
# 必须输出 valid
```

---

## 七、Relations

- 关联任务：goodbj/AI_Memory#406（五平台无人值守登录发贴技能沉淀）
- 引擎：`goodbj/09_social-auto-upload`（MIT，dreammis  fork）
- 兄弟技能：抖音/快手/B站/小红书 auto-publish（待建）
