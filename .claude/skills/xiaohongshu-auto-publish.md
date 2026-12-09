---
name: 小红书无人值守登录发贴
description: 小红书创作服务平台（creator.xiaohongshu.com）通过接管已登录浏览器标签发布视频笔记的完整流程。使用场景：需要小红书登录、续期、发视频笔记、采数据时调用。覆盖「接管已登录浏览器标签 + 发布按钮 custom element」全链条。
category: publishing
permalink: ai-memory/skills/xiaohongshu-auto-publish/skill
related: [[五平台无人值守发贴任务]]
related_autohub: true
---

# 小红书无人值守登录发贴

> 平台：小红书创作服务平台（https://creator.xiaohongshu.com）
> 引擎：dreammis/social-auto-upload（09 侧装于 `E:/AI/orca_workspaces/09_YouPick/09_social-auto-upload`）
> 状态：2026-12-09 实发视频笔记已跑通（13:21 笔记管理页显示「审核中 / 猫鼠大战！这猫怎么这么横」）
> 关联任务：goodbj/AI_Memory#406

---

## 一、核心路径（背下来）

| 项 | 路径 |
|----|------|
| 主站 | `https://www.xiaohongshu.com/explore` |
| 创作服务平台 | `https://creator.xiaohongshu.com` |
| 发布页 | `https://creator.xiaohongshu.com/publish/publish?source=official` |
| 笔记管理 | `https://creator.xiaohongshu.com/new/note-manager?source=official` |
| 登录真源 | 老泡儿已登录浏览器会话（主站登录态会带到创作服务平台） |
| 素材 | `G:/SD/ComfyUI/ComfyUI_windows_portable/ComfyUI/output/T8_Director/a4f0279d/82fb2611_00001_.mp4` |

小红书同抖音/快手/B站：**主路径是接管已登录浏览器标签页**，不依赖 sau 独立浏览器的 storage_state。创作服务平台直接打开可能是短信登录页，但主站已登录时，点主站左侧「发布」会跳进已登录的发布页。

---

## 二、登录与发布（正路：接管已登录浏览器）

### 1. 确认主站登录

打开 `https://www.xiaohongshu.com/explore`，左侧菜单有「发布 / 通知 / 消息 / 我」，说明主站已登录。

直接打开 `https://creator.xiaohongshu.com` 可能落到短信登录页；不要在这个页面卡住，回主站点「发布」，新标签会进 `creator.xiaohongshu.com/publish/publish?source=official`，右上角显示账号名「查号台」。

### 2. 上传视频

1. 在创作服务平台点「发布笔记」→ 选「上传视频」（URL 带 `target=video`）。
2. Magpie `upload` 到「上传视频」按钮（如 `e30`）可直接落到内部 file input，页面立刻显示「上传中」。
3. 等进度到 100%，出现「重新上传」和视频文件名，按钮「发布」从 disabled 变可用。

### 3. 填写内容

| 字段 | 值/操作 |
|------|--------|
| 标题 | `猫鼠大战！这猫怎么这么横`（20 字限制，12/20） |
| 正文 | `猫鼠大战！这猫怎么这么横` |
| 话题 | 点推荐话题「#喵星电影发烧友」，正文自动加 `#喵星电影发烧友[话题]#` |
| 封面 | 默认截取第一帧，可不改；「PK封面」开关默认关 |
| 原创声明 | 短视频 <15 秒时 disabled，不影响发布 |
| 定时发布 | 默认关 |
| 发布 | 见下方坑 4，普通 click 会被 custom element 挡住 |

发布成功后页面跳 `/publish/success`，显示「发布成功 / 0 秒后将返回发布页」。

验收到 `https://creator.xiaohongshu.com/new/note-manager?source=official`：
```
猫鼠大战！这猫怎么这么横  00:04  审核中  2026-12-09 13:21
```

---

## 三、坑与解法（血泪，条条实测）

### 坑 1：创作服务平台直接打开是短信登录页
- 现象：打开 `https://creator.xiaohongshu.com` → `/login`，要手机号+验证码。
- 解法：回主站 `https://www.xiaohongshu.com/explore`，点左侧「发布」，新标签进创作服务平台，右上角显示「查号台」即登录态已带过去。

### 坑 2：PK封面引导弹窗
- 现象：视频上传后弹「视频可以PK封面啦」，挡住后续操作。
- 解法：点「我知道了」关掉。

### 坑 3：低分辨率警告不是错误
- 现象：上传后提示「视频分辨率较低，建议上传1080P及以上」。
- 结论：只是建议，不阻断发布，横版 800×448 视频照样能发。

### 坑 4：「发布」是 custom element，不是普通 button
- 现象：Magpie click `button "发布"` 报 `UNACTIONABLE: covered by <xhs-publish-btn>`；普通 `w.click()` 也没提交。
- DOM：外层 `<xhs-publish-btn is-publish="true" submit-disabled="false">`，内部按钮是框架渲染的。
- 正解：evaluate 直接调组件方法：
  ```js
  const w = document.querySelector('xhs-publish-btn');
  w._onPublish();
  ```
  调用后页面跳 `/publish/success`，显示「发布成功」。

### 坑 5：笔记管理侧栏文字点不动
- 现象：点侧栏「笔记管理」的 image 元素跳到 Builder hub。
- 解法：evaluate 找 `.d-menu-item` 中 textContent 含「笔记管理」的 div，直接 `.click()`。

---

## 四、验收命令

```bash
# 笔记管理页（权威验收）
# https://creator.xiaohongshu.com/new/note-manager?source=official
# 作品出现 + 状态「审核中」= 发布成功
```

---

## 五、Relations

- 关联任务：goodbj/AI_Memory#406（五平台无人值守登录发贴技能沉淀）
- 引擎：`goodbj/09_social-auto-upload`（MIT，dreammis fork）
- 兄弟技能：视频号 `shipinhao-auto-publish`（commit a80e057）；抖音 `douyin-auto-publish`（commit 7da8b19）；快手 `kuaishou-auto-publish`（commit 0cf011e）；B站 `bilibili-auto-publish`（commit be75c24）
