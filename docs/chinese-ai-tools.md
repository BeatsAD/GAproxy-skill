# 用国产 AI 工具修复 Gemini 和 Antigravity 登录

优先发送 [README 中的两句话](../README.md#两句话安装和修复)。第一句让 AI 按[自动安装入口](../INSTALL.md)定位技能目录并完成安装，第二句调用已安装的技能修复登录。

如果工具的本地权限限制了自动安装，可以使用下面的导入入口。[下载独立 Skill ZIP](https://github.com/BeatsAD/GAproxy-skill/releases/latest/download/google-desktop-oauth-triage.zip)。直接导入 ZIP，或按工具说明解压，把 `google-desktop-oauth-triage` 整个文件夹交给工具。目录内的 `SKILL.md`、`references/` 和 `scripts/` 需要放在一起。

排查 Gemini 或 Antigravity 时，在出现问题的 Windows 或 Mac 上打开 AI 工具的本地会话。系统代理、进程环境、回环端口和 TUN 路由都是主机相关的。

## 豆包电脑版／豆包工作

1. 打开豆包电脑版的「工作」入口，或使用豆包工作桌面端，进入技能页面。
2. 点击右上角「添加 → 上传技能」，选择解压后的 `google-desktop-oauth-triage` 文件夹。
3. 新建任务，选择「本地电脑」。选中已导入的技能，发送下方提示词。确认它能访问故障主机上的日志和终端。若会话只有文件或界面操作权限，按下方的方法在系统终端执行命令。

[豆包工作技能说明](https://www.doubao.com/work/docs/zh-cn/articles/081010973544) · [豆包工作本地电脑说明](https://www.doubao.com/work/docs/zh-cn/articles/705018132598)

## TRAE

1. 将解压后的 `google-desktop-oauth-triage` 复制到本地项目的 `.trae/skills/`，得到 `.trae/skills/google-desktop-oauth-triage/SKILL.md`。
2. 也可在 IDE 的「设置 → 技能与命令 → 创建 → 项目」上传独立 ZIP。如果导入后只生成了清单，把解压目录里的 `references/` 和 `scripts/` 放到该 `SKILL.md` 同级。
3. 打开对应本地项目，在 Agent 会话选择技能。按当前终端权限确认只读命令，避免用云端任务检查本机代理。

[TRAE Skill 文档](https://docs.trae.cn/ide_skills) · [TRAE 本地 Agent](https://docs.trae.cn/ide_get-started-with-the-agent-window)

## 腾讯 WorkBuddy

1. 在桌面端打开「专家 · 技能 · 连接器」，切到「技能」。
2. 点击「添加技能 → 上传技能」，选中独立 ZIP，在「已安装」中找到并启用 `google-desktop-oauth-triage`。
3. 新建本地任务，选中该技能。确认工作目录或文件访问范围包含排查资料，并按提示批准需要的本机命令。

[WorkBuddy 技能说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) · [WorkBuddy 本地工作台](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)

## 千问

- **千问办公桌面端。** 在「扩展 → 技能」中安装本地的 `SKILL.md` 及辅助文件，或把完整文件夹复制到 `~/.qwenworkcn/skills/`。从本机任务调用该技能。若终端权限受限，使用下方的终端执行方式。[千问办公技能说明](https://docs.qwenwork.cn/features/skills)
- **Qwen Code。** 把完整文件夹复制到本地项目的 `.qwen/skills/` 或个人目录 `~/.qwen/skills/`。从故障主机打开 Qwen Code，用 `/skills` 确认技能已识别，再请它使用 `google-desktop-oauth-triage` 排查。[Qwen Code 技能文档](https://qwenlm.github.io/qwen-code-docs/zh/users/features/skills/)

## 发起一次修复

选择已导入的技能后，可以直接发送以下内容，把应用名替换成实际要修复的一款。

```text
请使用 google-desktop-oauth-triage 排查 Gemini 或 Antigravity 的 Google 登录失败。
先确认你的终端和日志都来自这台故障电脑，再用只读命令检查登录失败阶段、代理监听和令牌接口连通性。
根据结果提出并执行我授权的修复。需要改动系统路由、DNS 或 TUN 时，先告诉我会改什么并等待确认。
我会自行选账号并完成浏览器授权。随后请核对客户端是否成功换取令牌，以及退出重开后登录是否仍有效。
```

只有普通豆包或千问聊天、云端任务，或工具无法执行故障主机上的终端命令时，可让它读 `SKILL.md` 和对应系统指南，再由你在本机 PowerShell 或终端执行其中的步骤。发给 AI 的结果只需包含必要的错误类型、时间、域名和脱敏探测状态。Google 登录密码、授权码、完整回调 URL 和令牌留在本机。

[Windows 排查指南](../skills/google-desktop-oauth-triage/references/windows.md) · [macOS 排查指南](../skills/google-desktop-oauth-triage/references/macos.md)
