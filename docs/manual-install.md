# 手动安装与兼容说明

日常使用可直接发送 [README 的两句话](../README.md#两句话安装和修复)。自动安装受限时，可以使用客户端的导入入口，或手动放置 Skill 文件夹。豆包工作、TRAE、WorkBuddy、千问办公和 Qwen Code 的具体入口见[国产 AI 工具指南](chinese-ai-tools.md)。

## 按目录安装

解压[独立 Skill ZIP](https://github.com/BeatsAD/GAproxy-skill/releases/latest/download/google-desktop-oauth-triage.zip)，把 `google-desktop-oauth-triage/` **整个文件夹**复制到下表的任一适用目录。如果使用[仓库源码 ZIP](https://github.com/BeatsAD/GAproxy-skill/archive/refs/heads/main.zip)或克隆仓库，取其中的 `skills/google-desktop-oauth-triage/`。保留 `SKILL.md`、`references/` 和 `scripts/` 的相对位置。

Windows 中 `~` 指当前用户目录，通常是 `%USERPROFILE%`。项目目录以打开的项目根目录为基准。

| 工具 | 个人目录 | 项目目录 | 官方文档 |
| --- | --- | --- | --- |
| Codex | `~/.agents/skills/` | `.agents/skills/` | [安装示例](https://developers.openai.com/api/reference/cli#installation) |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` | [Skills](https://cursor.com/help/customization/skills) |
| GitHub Copilot（VS Code 或 CLI） | `~/.copilot/skills/` | `.github/skills/` | [VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) · [CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` | [Skills](https://geminicli.com/docs/cli/skills/) |
| Google Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` | [Skills](https://antigravity.google/docs/skills?tab=ide) |
| Windsurf / Devin Local | 现行 Devin Local 使用 `~/.config/devin/skills/` | `.windsurf/skills/` | [Skills](https://docs.devin.ai/desktop/devin-local/customizations#skills) |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` | [Skills](https://opencode.ai/docs/skills/) |

安装后启动新会话，选择 `google-desktop-oauth-triage` 或发送 README 中的第二句话。只支持读取工作区文件的工具，可以打开仓库并直接读取 [SKILL.md](../skills/google-desktop-oauth-triage/SKILL.md) 和对应平台参考文件。

## 使用本机权限受限的会话

进程、代理和路由检查需要在故障机器上执行。使用远程 Agent、云环境、WSL 或容器时，在故障主机按 [Windows 指南](../skills/google-desktop-oauth-triage/references/windows.md)或 [macOS 指南](../skills/google-desktop-oauth-triage/references/macos.md)运行命令，再把脱敏结果交给 AI 分析。若故障影响了当前工具本身的登录，可换用另一款工具，或直接在本机终端排查。

旧版 `macos-google-oauth-triage` 的仓库地址和入口仍可用。旧版 Git 安装更新后会转到新版清单，新安装使用 `google-desktop-oauth-triage` 文件夹。
