# macOS 排查与修复

## 找到客户端日志和代理路径

- Gemini 的诊断日志通常位于 `~/Library/Caches/com.google.GeminiMacOS/Logs/`。查 `Exchanging authorization code`、`Failed to exchange auth code` 和 `Stored credential successfully`。一些版本将 curl 28 映射为 `Transport error: 86`，以同次请求的相邻记录为准。
- Antigravity 可检查 `~/Library/Logs/Antigravity/language_server.log` 和 `main.log`。比较 `oauth2.googleapis.com/token`、`userInfo`、`loadCodeAssist`、`availableModels` 谁先失败。路径随版本变化时，用应用自己的诊断入口定位。
- 用 `scutil --proxy` 看系统配置。用 `lsof -nP -iTCP:<端口> -sTCP:LISTEN` 确认已知代理端口的进程归属。结合客户端 PID、实际发送请求的子进程及代理连接记录。回调异常时可检查应用 Info.plist 的 URL scheme 或日志中记录的回环监听。

没有 Python 时，用系统 curl。例子里第二条命令的地址替换为已确认的本地 HTTP 代理。

```bash
oauth_token_url=https://oauth2.googleapis.com/token
oauth_proxy_url=http://127.0.0.1:7897
curl -q -sS --connect-timeout 5 --max-time 8 --noproxy '*' \
  --output /dev/null --write-out 'http=%{http_code} proxy_connect=%{http_connect}\n' \
  --data grant_type=authorization_code "$oauth_token_url"
curl -q -sS --connect-timeout 5 --max-time 8 --proxy "$oauth_proxy_url" --noproxy '' \
  --output /dev/null --write-out 'http=%{http_code} proxy_connect=%{http_connect}\n' \
  --data grant_type=authorization_code "$oauth_token_url"
```

## 仅为一次启动带上代理

先用 `open -h` 核对系统支持 `--env`。正常退出目标应用，确认实际安装路径和代理端口。例子以 Antigravity 为例。

```bash
oauth_app_path=/Applications/Antigravity.app
oauth_proxy_url=http://127.0.0.1:7897
/usr/bin/open -a "$oauth_app_path" \
  --env "HTTPS_PROXY=$oauth_proxy_url" \
  --env "HTTP_PROXY=$oauth_proxy_url" \
  --env 'NO_PROXY=localhost,127.0.0.1,::1'
```

验证进程重新启动，语言服务和令牌请求确实走代理。应用忽略变量时，可对授权范围内的 TUN 开关做验证，用 `route -n get` 查看目标 IP 经哪个接口。Clash Verge 的 TUN 可能暂时改变 macOS DNS。[Clash Verge macOS 说明](https://www.clashverge.dev/faq/macos.html)

## 已验证的案例

- Antigravity 使用进程代理后，原账号及模型列表恢复。应用更新重启后曾丢失临时变量并复发。
- Gemini 注入进程代理变量后仍超时。开启 Clash Verge TUN 后换令牌成功。再次启动时未设置显式代理变量，聊天界面仍可正常打开。
