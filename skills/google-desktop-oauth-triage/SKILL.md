---
name: google-desktop-oauth-triage
description: 修复 Windows 或 macOS 上 Gemini、Antigravity 客户端的 Google 登录网络故障。适用于网页授权成功但应用卡住、令牌请求超时或更新后账号与模型列表加载失败，重点检查代理、VPN 与 TUN 路由。Fix proxy and VPN routing issues that prevent Gemini or Antigravity from signing in.
---

# Google 桌面应用登录排查

确认有故障的应用、它所在的操作系统和本机执行权限。日志与流量应在故障应用所在的主机上检查。即使会话能读取本机附件，也要确认终端和 `localhost` 对应同一台故障主机。会话只能聊天，或命令在云端、WSL、容器或其他主机执行时，把相应参考里的命令交给用户在故障主机运行，并接收脱敏结果。用户只要求分析时，保持只读。

- macOS 查看 [macOS 排查与修复](references/macos.md)。
- Windows 查看 [Windows 排查与修复](references/windows.md)。
- 如果入口是网页、PWA 或 Gemini in Chrome，先查实际浏览器配置、Google 账号和网站会话。根据应用版本和日志确认是否另外存在原生客户端的 OAuth 回调与令牌请求。

若导入界面只保留了 `SKILL.md`，请从原包定位对应的 `references/` 和 `scripts/`，再继续排查。

## 从日志确定失败阶段

1. **回调。** 对照一次登录的时间。如果客户端还未收到回调，根据应用实现检查本地回环监听或应用 URL 注册。日志出现 `Exchanging authorization code` 时，继续查换令牌请求。
2. **令牌交换或刷新。** `DEADLINE_EXCEEDED`、`context deadline exceeded` 或 curl 28 表示请求超时。确认实际发请求的进程和路径。遇到 `invalid_grant`、资格或权限错误时，根据实际错误检查账号和授权流程。优先复用最近一次用户发起的请求记录。
3. **应用接口。** 账号与模型列表同时加载失败时，先检查令牌刷新是否失败。短请求正常、只有长流式响应报 `tls: bad record MAC` 时，按流式请求和代理链路另查。

只提取时间、错误类型与必要域名。浏览器授权链接、授权码、令牌、账号详情和原始日志留在本机。密码、多因素验证和账号选择由用户处理。

## 对照连通性

确认代理监听和请求进程后，在故障主机、同一时段探测同一个 Google 令牌接口。脚本位于本 Skill 的 `scripts/probe_google_token.py`，需要 Python 3 和 curl。在 Windows 可用 `py -3` 或 `python`，macOS 可用 `python3`。平台参考提供无需 Python 的 curl 命令。

```text
python scripts/probe_google_token.py --proxy http://127.0.0.1:7897
```

用实际监听端口替换示例。省略 `--proxy` 时只探测系统路由。此探测绕过显式代理，仍可能经过 TUN/VPN。无凭据 POST 通常得到 `http=400`，可用来判断连接是否收到响应。`proxy_connect=200` 只说明代理建立了隧道，后续请求看 `http` 和 `curl_exit`。CLI 探测无法代替应用自身的 OAuth 验证。

## 修复并验收

1. **应用级代理。** 优先用应用提供的代理设置。确认客户端支持代理环境变量时，可按平台参考正常退出并为一次启动注入代理，保留本地回环的绕过。核对新进程与真正发请求的子进程。更新器启动的新进程可能丢失这组变量。
2. **TUN 或现有代理的虚拟网卡。** 显式代理可达而客户端仍超时时，先核对实际转发路径。确需调整整机路由或 DNS 时，在用户授权范围内用代理客户端的正常开关操作，记录原状态并沿用现有分流规则。仅获临时验证授权，或结果未达到「验证通过才保留」的条件时，恢复该次调整。显式代理也超时时，先查监听、规则或出口。
3. **用真实登录确认。** 对仍然未登录的目标发起一次新登录，等待用户完成浏览器授权，查看应用日志确认交换或刷新成功，再核对聊天界面、原账号或模型列表。应用当前已登录时可在授权范围内验证会话与重开行为，保留现有会话。需要持续恢复时，退出重开再验。应用更新后及长期运行的表现各自验证。

交代失败阶段、对应证据、改动与恢复结果。分别记录是否通过探测、真实登录或令牌刷新、退出重开。只在实际验收通过时报告对应步骤成功。[Google 桌面应用 OAuth 流程](https://developers.google.com/identity/protocols/oauth2/native-app)
