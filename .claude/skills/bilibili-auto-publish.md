---
name: B站无人值守登录发贴
description: 哔哩哔哩创作中心（member.bilibili.com）通过接管已登录浏览器标签实现登录态验活、视频上传、封面/声明/标题填写并投稿的完整流程。使用场景：需要 B站登录、续期、发视频、采数据时调用。覆盖「接管已登录浏览器标签 + Windows 原生文件对话框」全链条。
category: publishing
permalink: ai-memory/skills/bilibili-auto-publish/skill
related: [[五平台无人值守发贴任务]]
related_autohub: true
---

# B站无人值守登录发贴

> 平台：哔哩哔哩创作中心（https://member.bilibili.com）
> 引擎：dreammis/social-auto-upload（09 侧装于 `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload`）
> 状态：2026-12-09 实发视频已跑通（13:12:47 投稿成功，内容管理页显示「已发布 1」）
> 关联任务：goodbj/AI_Memory#406

---

## 一、核心路径（背下来）

| 项 | 路径 |
|----|------|
| 主站 | `https://www.bilibili.com` |
| 投稿页 | `https://member.bilibili.com/platform/upload/video/frame` |
| 内容管理 | `https://member.bilibili.com/platform/upload-manager/article` |
| 真源 | 老泡儿已登录的 Chrome 标签页（Magpie Browser 接管） |
| 素材 | `G:/SD/ComfyUI/ComfyUI_windows_portable/ComfyUI/output/T8_Director/a4f0279d/82fb2611_00001_.mp4` |

B站同抖音/快手：**不要用 sau 独立浏览器上传**。登录态绑在活着的浏览器会话，正路是接管已登录 Chrome 标签页。

---

## 二、登录与上传（正路：接管已登录浏览器）

### 1. 确认登录

老泡儿打开 `https://www.bilibili.com` 或 `https://member.bilibili.com` 并确认登录；接管页面右上角应显示头像/账号名及「在bilibili星球第 N 天」。

### 2. 打开投稿页并上传视频

导航到投稿页后，B站上传控件是隐藏 `<input type=file>`，Magpie 的 `upload` 工具对第一个/第二个 input 会出现「Chose 1 file」但页面 `files.length` 仍为 0。**正路是走 Windows 原生「打开」文件对话框**：

1. 用 Windows MCP 点击页面上的「上传视频」按钮（或上传区），弹出系统窗口「打开」。
2. 在文件名栏输入绝对路径：
   `G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4`
3. 回车/点「打开」。页面出现 `82fb2611_00001_` +「上传完成」即成功。

### 3. 短信验证（2026-12-09 实测卡点）

B站在上传后弹了「请完成短信验证」到注册手机号 `189********`。这需要老泡儿本人提供验证码/完成验证，智能体不替他收码。验证通过后发布表单继续可填。

---

## 三、填写表单并投稿

| 字段 | 值/操作 |
|------|--------|
| 标题 | `猫鼠大战！这猫怎么这么横` |
| 简介 | 同一文案；注意简介是 Quill 编辑器 `.ql-editor`，普通 `type` 会打到隐藏的 mention input，需用 DOM 写入 `<p>...</p>` 并触发 `input` 事件 |
| 分区 | 默认「动物」可保留 |
| 标签 | 默认「生活记录 / 记录」可保留 |
| 封面 | **必填**。点「添加封面」→ 选一张系统推荐封面（默认第一张可用）→ 点「完成」；封面预览 `.cover-img` 有 `background-image: url(...)` 即成功 |
| 创作声明 | **必填**。点下拉选「内容无需标注」 |
| 定时发布 | 关闭（默认即关） |
| 投稿 | 点「立即投稿」→「提交中...」→「完成上传 / 恭喜你上传第一个稿件，成为UP主」 |

发布成功后到内容管理页验收：
`https://member.bilibili.com/platform/upload-manager/article`

2026-12-09 实证：
```
视频管理
全部稿件 1
已发布 1
猫鼠大战！这猫怎么这么横  00:00:04
2026年12月09日 13:12:47
```

---

## 四、坑与解法（血泪，条条实测）

### 坑 1：Magpie upload 不落到 B站 input
- 现象：`upload` 到「选择文件」按钮返回 `Chose 1 file`，但 `document.querySelectorAll('input[type=file]')` 的 `files.length` 都是 0。
- 即使强制把第二个 input 改成 `display:block`，再 upload 仍为 0。
- 解法：走 Windows 原生「打开」文件对话框，手动输入绝对路径。

### 坑 2：多显示器坐标别点错
- 主屏是 `DISPLAY2 (0,0,1920,1080)`，扩展屏是 `DISPLAY1 (1920,0,3360,900)`；截图 scale 1.75。
- 用 Windows MCP 的虚拟桌面坐标，别用图片像素当屏幕坐标。

### 坑 3：短信验证必须老泡儿本人处理
- 上传后弹「请完成短信验证」到注册手机号，智能体不代收验证码。
- 老泡儿说「好了」之后继续填表发布。

### 坑 4：简介 Quill 编辑器 type 打不进去
- 现象：对 `textbox [ref=e70]` 用 `type`，`document.activeElement` 是隐藏的 `input.mention-hidden-input`，`.ql-editor` 还是 `<p><br></p>`。
- 解法：evaluate 找 `.ql-editor[data-placeholder*='填写更全面']`，设置 `innerHTML = '<p>猫鼠大战！这猫怎么这么横</p>'`，派发 `input` 事件。

### 坑 5：封面必填
- 现象：点「立即投稿」提示「请先上传封面」。
- 解法：点「添加封面」→ 在「封面制作」弹窗里选一张系统推荐视频帧 → 点「完成」。不一定要上传本地图片。

### 坑 6：创作声明必填
- 现象：选完封面再投，提示「请添加创作声明」。
- 解法：创作声明下拉选「内容无需标注」。

### 坑 7：投稿成功页不是内容管理页
- 现象：点「立即投稿」后等几秒，页面显示「完成上传 / 恭喜你上传第一个稿件，成为UP主」，提供「查看进度 / 再投一个」。
- 验收还得去 `https://member.bilibili.com/platform/upload-manager/article` 看「已发布 1」和作品条目。

---

## 五、验收命令

```bash
# 内容管理页（权威验收）
# https://member.bilibili.com/platform/upload-manager/article
# 作品出现 + 已发布 1 = 发布成功
```

---

## 六、Relations

- 关联任务：goodbj/AI_Memory#406（五平台无人值守登录发贴技能沉淀）
- 引擎：`goodbj/09_social-auto-upload`（MIT，dreammis fork）
- 兄弟技能：视频号 `shipinhao-auto-publish`（commit a80e057）；抖音 `douyin-auto-publish`（commit 7da8b19）；快手 `kuaishou-auto-publish`（commit 0cf011e）；小红书 auto-publish（待建）
