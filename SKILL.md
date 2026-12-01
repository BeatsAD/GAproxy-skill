---
name: macos-google-oauth-triage
description: 排查 macOS 上 Gemini、Antigravity 等 Google 桌面应用的浏览器授权与客户端登录问题。适用于网页提示授权完成但应用卡在登录页、OAuth 令牌请求超时，或更新重启后账号和模型列表同时加载失败的场景。
---

# 排查 macOS 上的 Google 桌面应用登录

先定位登录中断在哪一步。浏览器授权、本地回调、客户端换取或刷新令牌、应用加载账号是不同的网络操作。优先使用用户刚完成的那次登录记录。用户只要求分析时，保持只读。

## 从日志确定失败阶段

- **回调阶段。** 对照一次登录的时间查看客户端日志。只有网页显示成功时，检查回调是否到达客户端。根据实际实现检查本地回环监听或应用 URL 的注册情况。日志出现 `Exchanging authorization code` 时，继续查换令牌请求。
- **令牌请求阶段。** `DEADLINE_EXCEEDED`、`context deadline exceeded` 或客户端记录的 curl 超时指向请求未及时完成。结合发送进程和网络对照判断。遇到 `invalid_grant`、账号资格或权限错误时，按服务端返回的错误继续查。单凭 HTTP 状态码无法确认具体账号问题。
- **账号和模型加载阶段。** 更新重启后账号和模型列表同时消失时，检查令牌刷新和语言服务的错误时间。登录、账号和模型列表都正常，仅长对话报 `tls: bad record MAC` 时，检查流式请求对应的代理链路。

Gemini 的诊断日志通常位于 `~/Library/Caches/com.google.GeminiMacOS/Logs/`。关注 `Exchanging authorization code`、`Failed to exchange auth code` 和 `Stored credential successfully`。有版本将 curl 超时码 28 映射为内部 `Transport error: 86`，以同次登录里相邻的超时记录为准。

Antigravity 可查看 `~/Library/Logs/Antigravity/language_server.log` 和同目录的 `main.log`。检查 `oauth2.googleapis.com/token`、`userInfo`、`loadCodeAssist` 和 `availableModels` 哪个先失败。仅从日志提取时间、错误类型和必要的域名。浏览器的授权链接、授权码、令牌、账号详情和原始日志留在本机。

## 检查代理路径

用 `scutil --proxy` 查看当前系统代理。确认代理监听地址、端口和归属，并核对发请求的实际进程。Antigravity 需要同时关注语言服务进程。进程环境和系统代理设置只能提供线索，实际路由、代理连接记录和端到端登录结果可确认请求路径。

用同一台 Mac、同一时段和同一个 Google 令牌接口做无凭据对照。脚本从本 Skill 的目录运行，需要 Python 3 和 curl。把示例端口换成已核实的本地代理端口。只检查系统路由这一侧时可省略 `--proxy`。

```bash
python3 scripts/probe_google_token.py --proxy http://127.0.0.1:7897
```

脚本发出的 POST 缺少登录凭据，收到 HTTP 400 可作为连通性证据。`proxy_connect` 只表示 HTTP 代理的 CONNECT 协商结果，后续请求看 `http` 和 `curl_exit`。第一条探测绕过显式代理，但仍受系统路由影响，TUN 或其他 VPN 开启时可能已被接管。若日志证实客户端换令牌超时，而同一接口经代理可达，优先检查客户端请求怎样进入代理链路。

## 修复并验收

1. **先试应用级设置。** 使用应用提供的代理项。对已知支持代理环境变量的客户端，可正常退出并用 `open -a` 的 `--env` 为这次启动注入 `HTTPS_PROXY`、`HTTP_PROXY`，同时用 `NO_PROXY` 保留 `localhost,127.0.0.1,::1` 的本地回调。只针对已确认的应用，核对新进程和实际发请求的子进程。应用更新器可能在重启时丢失这组变量。
2. **应用级方式仍超时时，考虑 TUN。** 如果现有代理提供 TUN 或虚拟网卡，可在用户已授权改变系统路由和 DNS 的范围内开启，沿用现有分流规则。记录原开关状态，用代理客户端的正常开关操作。确认目标端点经过预期接口，重新跑一次无凭据探测。仅获临时验证授权时，在验证后恢复原开关状态。经代理同样超时时，优先检查代理出口和规则。
3. **用真实登录确认。** 从应用发起一次新登录，由用户选择账号并完成必要的授权。观察令牌交换或刷新成功，再核对桌面端界面。Gemini 应能进入聊天界面，Antigravity 应能加载原账号及模型列表。用户目标包含持续恢复时，正常退出重开，再验证已登录状态和相关接口仍可用。区分重开验证、应用更新后验证和长期运行验证。

例如，先确认 Antigravity 已退出、路径和代理地址正确，并用 `open -h` 确认系统支持 `--env`，再这样启动一次。

```bash
oauth_app_path=/Applications/Antigravity.app
oauth_proxy_url=http://127.0.0.1:7897
/usr/bin/open -a "$oauth_app_path" \
  --env "HTTPS_PROXY=$oauth_proxy_url" \
  --env "HTTP_PROXY=$oauth_proxy_url" \
  --env 'NO_PROXY=localhost,127.0.0.1,::1'
```

结束时交代发现的失败阶段、采用的设置、已通过的验证和仍未证实的环节。探测成功或开关显示已开启，只能作为链路证据。

## 两次实测的差异

- Antigravity 曾在浏览器回调后换令牌超时，更新后还出现刷新超时及模型列表失败。给应用和语言服务带上本次启动的代理配置，原账号及模型列表恢复。
- Gemini 的同类超时在注入代理变量后仍存在。开启 Clash Verge 的 TUN 并沿用原有规则后，客户端完成令牌交换，随后在无显式代理环境变量的情况下退出重开，仍可进入聊天界面。

[Google 桌面应用 OAuth 流程](https://developers.google.com/identity/protocols/oauth2/native-app) · [Clash Verge 系统代理与 TUN](https://www.clashverge.dev/guide/term.html)
