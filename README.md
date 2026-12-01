# GAproxy-skill

![GAproxy-skill 封面，展示客户端经代理完成登录的路径](assets/readme-cover.webp)

修复 **Gemini 和 Antigravity 客户端**因代理、VPN 或 TUN 路由异常导致的 Google 登录失败。支持 **Windows 和 macOS**，可交给 AI 编程工具排查，也可直接在本机终端执行。

Fix network-related sign-in failures in Gemini and Antigravity on Windows and macOS. Use this skill with your coding agent or follow the platform guides from a local terminal.

[下载独立 Skill ZIP](https://github.com/BeatsAD/GAproxy-skill/releases/latest/download/google-desktop-oauth-triage.zip) · [国产 AI 工具指南](docs/chinese-ai-tools.md) · [查看 Skill](skills/google-desktop-oauth-triage/SKILL.md) · [Windows 指南](skills/google-desktop-oauth-triage/references/windows.md) · [macOS 指南](skills/google-desktop-oauth-triage/references/macos.md)

## 两句话安装和修复

在故障电脑的 AI 工具里，使用能访问本机文件或终端的会话。适用于豆包工作「本地电脑」、TRAE、WorkBuddy、千问办公、Qwen Code 以及下方列出的其他工具。

**第一句话，自动安装。**

```text
请读取 https://raw.githubusercontent.com/BeatsAD/GAproxy-skill/main/INSTALL.md，直接把 GAproxy-skill 安装到当前 AI 工具，并验证安装结果。
```

**第二句话，调用修复。** 将示例中的 Gemini 换成实际出问题的应用。

```text
请使用已安装的 google-desktop-oauth-triage 修复这台电脑的 Gemini 客户端登录失败，必要时直接读取本机 SKILL.md，并验收退出重开后的登录状态。
```

两步由 AI 工具执行。系统或工具弹出的权限批准仍由你确认，Google 账号授权也由你完成。安装目录和验证步骤见[自动安装入口](INSTALL.md)。

已有旧版时，对同一个 AI 工具说「请按自动安装入口升级 GAproxy-skill，并告诉我旧版备份路径」。需要恢复旧版时，让工具使用安装器报告的备份路径回退。[升级与回退](INSTALL.md#已安装旧版时升级或回退)

## 什么情况适合用

- 浏览器提示授权成功，Gemini 或 Antigravity 仍停在登录页。
- Antigravity 更新重启后，账号和模型列表同时加载失败。
- 客户端日志显示 Google OAuth 令牌交换或刷新超时，需要确认请求实际走哪条网络路径。

先看本机日志确定失败阶段，再对照系统路由和显式代理的连通性。修复后用一次真实登录核对客户端能否取得令牌，并恢复聊天界面或模型列表。

## 选择平台

- [Windows 指南](skills/google-desktop-oauth-triage/references/windows.md) 包含 Windows 系统代理和 WinHTTP 检查、PowerShell 下的连通性对照与单次启动代理。Windows 上的 Gemini 网页、PWA 和 Chrome 集成按浏览器流程排查。[Gemini in Chrome](https://support.google.com/gemini/answer/16283624)
- [macOS 指南](skills/google-desktop-oauth-triage/references/macos.md) 包含 Gemini、Antigravity 的日志位置、单次启动代理与 TUN 验收。

## 在 AI 编程工具中使用

### 国产 AI 工具

优先使用上方的自动安装指令。下表也列出了工具内的导入入口。

| 工具 | 导入入口 | 执行位置 |
| --- | --- | --- |
| 豆包电脑版／豆包工作 | 在豆包工作的技能页上传解压后的目录 | 选择故障机器的「本地电脑」 |
| TRAE | 把 Skill 文件夹复制到项目的 `.trae/skills/`，也可通过「技能与命令」导入 | 打开本地项目，使用 Agent 的本机终端 |
| 腾讯 WorkBuddy | 在技能页用「上传技能」导入独立 ZIP | 桌面端新建本地任务 |
| 千问 | 千问办公导入 Skill 目录。Qwen Code 使用 `.qwen/skills/` 或 `~/.qwen/skills/` | 选择千问办公的本机任务，或从故障机器启动 Qwen Code |

每款工具的导入步骤、可直接发送的修复提示词，以及会话只能提供文字指导时的做法见[国产 AI 工具指南](docs/chinese-ai-tools.md)。

### 其他 AI 编程工具

将独立 Skill ZIP 解压，把其中的 `google-desktop-oauth-triage/` **整个文件夹**复制到下表的任一适用目录。如果用的是[仓库源码 ZIP](https://github.com/BeatsAD/GAproxy-skill/archive/refs/heads/main.zip)或克隆仓库，取其中 `skills/google-desktop-oauth-triage/`。保留 `SKILL.md`、`references/` 和 `scripts/` 的相对位置。Windows 中 `~` 指当前用户目录，通常是 `%USERPROFILE%`。项目目录以打开的项目根目录为基准。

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

安装后启动新会话，选择 `google-desktop-oauth-triage`，或直接把下面的请求发给工具。工具没有 Skills 功能时，打开仓库作为工作区，让它读取清单和平台参考文件。

```text
请读取 skills/google-desktop-oauth-triage/SKILL.md 和适合当前系统的参考文件。
Antigravity 网页授权成功了，桌面端仍停在登录页。请先查本机日志和代理连通性，再根据证据提出修复。
```

检查本机进程、代理或路由时，在出问题的机器上使用能运行本机命令的会话。使用远程 Agent、云环境、WSL 或容器时，可在故障主机按平台指南运行命令，再把脱敏结果交给 AI 分析。如果故障影响了当前 AI 工具自己的登录，可用另一款工具或直接运行命令。

旧版 `macos-google-oauth-triage` 的仓库地址和入口仍可用。旧版 Git 安装更新后会转到新版清单，新安装用 `google-desktop-oauth-triage` 文件夹。

## 在终端单独检查

从仓库根目录运行以下命令，把示例端口换成已经核实的本地 HTTP 代理端口。省略 `--proxy` 时仅测试系统路由。两份平台指南也提供直接使用 curl 的命令。

```bash
python3 skills/google-desktop-oauth-triage/scripts/probe_google_token.py --proxy http://127.0.0.1:7897
```

```powershell
py -3 skills/google-desktop-oauth-triage/scripts/probe_google_token.py --proxy http://127.0.0.1:7897
```

| 结果 | 可以判断什么 |
| --- | --- |
| 系统路由超时，显式代理返回 `http=400` | 代理路径已收到 HTTP 响应。结合客户端日志和连接记录，确认应用请求走了哪条路径。 |
| 两条都返回 `http=400` | 两条探测都收到回应。TUN 或 VPN 已开启时，系统路由探测也可能经过它。 |
| `http=000`，`proxy_connect=407` | HTTP 代理拒绝建立隧道。检查代理选取和授权要求。 |
| `http=000` 且 curl 非零退出 | 此次探测没收到目标 HTTP 响应。结合 `curl_exit` 检查 DNS、连接、TLS 或代理出口。 |

脚本发送缺少凭据的 POST，所以 HTTP 400 是预期结果。`proxy_connect=200` 表示代理建立了隧道，`http` 是后续请求的状态码。真实登录是否成功，以客户端换取令牌及界面状态为准。脚本只读，不改代理、DNS 或应用设置。

## 验证范围

- **macOS 实机**。已验证 Gemini 开启 Clash Verge TUN 后完成登录并在重开后进入聊天界面。已验证 Antigravity 通过单次启动代理恢复账号及模型列表。
- **自动化测试**。[GitHub Actions](https://github.com/BeatsAD/GAproxy-skill/actions/workflows/checks.yml) 在 Windows 与 macOS 验证安装、升级、回退和无凭据探测，并在 Windows 验证 PowerShell 示例语法和子进程环境变量。各 AI 客户端的 Skill 识别和 Windows 上的真实账号登录以实机验收为准。

反馈问题时，提供系统和应用版本、出错阶段、错误类型及两条探测结果即可。请把账号详情、完整授权 URL、授权码、令牌和原始日志留在本机。

[MIT 许可证](LICENSE)
