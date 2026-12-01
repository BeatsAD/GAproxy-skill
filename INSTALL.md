# GAproxy-skill 自动安装

这份入口供收到「自动安装 GAproxy-skill」请求的 AI 工具执行。请直接在当前电脑安装并验证。只在当前会话确实缺少本机执行或文件写入权限时，说明受限环节。

## 确认要安装到哪款工具

先从当前应用和本机工具判断宿主、操作系统和用户目录。仅安装到发起请求的宿主。技能调用名是 `google-desktop-oauth-triage`。云端会话、容器和 WSL 中的安装目录属于各自环境。修复 Windows 或 macOS 上的应用需要能访问该应用所在的主机。

| 当前工具 | 安装器 `--agent` | 默认 Skills 目录 |
| --- | --- | --- |
| 豆包电脑版内的工作模式 | `doubao` | 当前配置的 `.doubao/agent_mode/workspace/.user_skills/` |
| 独立豆包工作 | `doubao-work` | 当前配置的 `.doubaowork/agent_mode/workspace/.user_skills/` |
| TRAE 中国版／TraeWork | `trae-cn` | `~/.trae-cn/skills/` |
| TRAE 国际版 | `trae` | `~/.trae/skills/` |
| 腾讯 WorkBuddy | `workbuddy` | `~/.workbuddy/skills/` |
| 千问办公桌面端 | `qwenwork` | `~/.qwenworkcn/skills/` |
| Qwen Code | `qwen-code` | `~/.qwen/skills/` |
| Codex | `codex` | `~/.agents/skills/` |
| Claude Code | `claude-code` | `~/.claude/skills/` |
| Cursor | `cursor` | `~/.cursor/skills/` |
| GitHub Copilot | `copilot` | `~/.copilot/skills/` |
| Gemini CLI | `gemini-cli` | `~/.gemini/skills/` |
| Google Antigravity | `antigravity` | `~/.gemini/config/skills/` |
| Devin Local | `devin-local` | `~/.config/devin/skills/` |
| OpenCode | `opencode` | `~/.config/opencode/skills/` |

豆包工作用已经初始化的用户目录。若发现多个配置，优先从当前会话的工作区定位生效目录，然后传入 `--skills-dir`。若目录尚未生成，需要先启动「本地电脑」工作任务。其他宿主如使用自定义位置或项目级安装，也可指定已验证的 Skills 根目录。Windows 中 `~` 指当前用户目录。

[火山引擎 Agent 自动安装参考](https://docs.volcengine.com/docs/agent-toolkit/agent-auto-install-guide?lang=zh) · [TRAE 技能目录](https://docs.trae.cn/ide_skills) · [千问办公技能目录](https://docs.qwenwork.cn/features/skills)

## 执行安装

1. 若本机已有 Python 3，从项目的[安装器源码](https://raw.githubusercontent.com/BeatsAD/GAproxy-skill/main/scripts/install_skill.py)下载 `install_skill.py` 到工作目录，查看源码后在当前主机运行。以 WorkBuddy 为例，macOS 用 `python3 install_skill.py --agent workbuddy`，Windows 用 `py -3 install_skill.py --agent workbuddy` 或 `python install_skill.py --agent workbuddy`。把 `workbuddy` 换成表里的当前宿主。安装器只下载和写入 Skill 文件。它会检查版本化包的 SHA-256，同一版本重复执行会保留已安装文件，发现不同内容会停止并报告路径。
2. 若本机没有 Python 3，由 AI 工具使用本机文件操作或系统内置命令完成安装。下载 [v0.1.0 Skill ZIP](https://github.com/BeatsAD/GAproxy-skill/releases/download/v0.1.0/google-desktop-oauth-triage.zip)到临时目录。macOS 可用 `curl` 下载、`shasum -a 256` 校验和 `ditto -x -k` 解压，Windows 可用 `Invoke-WebRequest`、`Get-FileHash -Algorithm SHA256` 和 `Expand-Archive`。SHA-256 应为 `34ef76563ff872c03b0fcad14adb591e831c0ff80317e176d0199caff2dbc5c7`。核对包中只有一个 `google-desktop-oauth-triage` 文件夹，内含 `SKILL.md`、`references/`、`scripts/` 和 `LICENSE`。将完整文件夹放到已验证的 Skills 根目录。保留与包内容不同的同名现有技能并报告冲突。
3. 核对目标文件夹下的 `SKILL.md`、`references/macos.md`、`references/windows.md` 和 `scripts/probe_google_token.py` 与发布包一致。若宿主支持刷新或列出技能，使用其本机入口确认能识别 `google-desktop-oauth-triage`。只有文件级验证时，报告「已安装到磁盘」，同时给出路径。后续一句话调用时，若当前会话仍未刷新，可直接读取该本机路径下的 `SKILL.md` 及其引用的文件。

本次请求只安装技能。应用登录排查和代理修复由下一条调用指令发起。
