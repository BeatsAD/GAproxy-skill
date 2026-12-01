# macOS Google OAuth Triage

用于排查 macOS 上 Gemini、Antigravity 等桌面应用的 Google 登录故障。典型表现是网页提示授权完成，客户端仍停在登录页，或更新重启后账号和模型列表同时消失。

This Codex skill traces Google desktop sign-in failures from browser authorization through token exchange. It includes a credential-free probe for comparing system routing with an explicit local proxy.

## 安装到 Codex

在出现故障的 Mac 上运行 Codex。将整个仓库克隆到个人 Skill 目录，或下载 GitHub ZIP 后，把解压目录重命名为 `macos-google-oauth-triage` 再移入该目录。目录中应同时包含 `SKILL.md` 和 `scripts/`。[Codex Skill 安装目录](https://developers.openai.com/api/reference/cli#installation)

```bash
mkdir -p "$HOME/.agents/skills"
git clone --depth 1 https://github.com/BeatsAD/macos-google-oauth-triage.git \
  "$HOME/.agents/skills/macos-google-oauth-triage"
```

在 Codex 对话中输入：

```text
$macos-google-oauth-triage Gemini 网页提示授权完成，但桌面端一直停在欢迎页。请先读取日志并对照代理连通性。
```

## 单独检查令牌接口

脚本需要 Python 3 和 curl。在仓库根目录运行，将示例的端口替换成当前本机代理实际监听的端口。省略 `--proxy` 时仅测试系统路由。

```bash
python3 scripts/probe_google_token.py --proxy http://127.0.0.1:7897
```

| 结果 | 可以判断什么 |
| --- | --- |
| 系统路由超时，显式代理返回 HTTP 400 | 代理路径已收到响应。结合客户端日志和连接记录，检查应用请求是否走了这条路径。 |
| 两条都返回 HTTP 400 | 两条探测都收到响应。TUN 或 VPN 已开启时，第一条也可能经过它。要确认客户端登录结果，仍需查看实际登录请求。 |
| 两条都超时，或 `http=000` | 探测没有收到 HTTP 响应。结合 `curl_exit` 检查 DNS、连接、TLS 或代理出口。 |

脚本发送缺少凭据的 POST，因此 HTTP 400 是预期结果，只能验证连通性。`proxy_connect` 是 HTTP 代理的 CONNECT 状态，`http` 才是后续请求收到的 HTTP 状态。脚本只输出状态和耗时，不更改代理或 DNS。

## 已验证的案例

- **Antigravity。** 浏览器回调已到达，桌面端换令牌超时。为该次启动带上代理后，账号和模型列表恢复。应用更新重启后曾丢失本次启动的代理配置。
- **Gemini。** 回调已到达，添加进程代理变量后仍超时。经用户确认开启 Clash Verge TUN 后，令牌交换成功，退出重开仍能进入聊天界面。

报告问题时，附上 macOS 和应用版本、出错阶段、错误类型及两条探测结果即可。请保留原始日志和浏览器授权链接在本机。

## 许可证

[MIT](LICENSE)
