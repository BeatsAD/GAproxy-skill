# Windows 排查与修复

在故障 Windows 主机的 PowerShell 执行。Antigravity 提供 Windows 客户端。Windows 上通过 Chrome 或 PWA 使用 Gemini 时，先确认是否是浏览器会话问题。根据实际应用、安装路径和日志选择排查流程。[Antigravity 下载](https://antigravity.google/download?os=windows) · [Gemini in Chrome](https://support.google.com/gemini/answer/16283624)

## 找到日志与请求进程

- 优先用应用的诊断入口或日志目录。Antigravity IDE 若提供 `Developer: Open Logs Folder`，从那里定位本次启动对应的日志。核对 `oauth2.googleapis.com/token`、`userInfo`、`loadCodeAssist` 和 `availableModels` 的错误顺序。日志位置随安装版本和产品形态变化。
- 打开 Windows **设置 → 网络和 Internet → 代理**，确认系统代理、代理脚本（PAC）和绕过配置。另用 `netsh winhttp show proxy` 只读查看 WinHTTP 配置。浏览器、WinHTTP 和应用自身的网络库可能各用不同的配置。[Windows 代理设置](https://support.microsoft.com/en-us/windows/experience/connectivity-networking/use-a-proxy-server-in-windows) · [WinHTTP 查询](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netsh-winhttp)
- 确认实际监听的本地端口和 PID。若客户端有语言服务等子进程，查询对应 PID 的连接或用代理客户端的连接面板核对转发。只向对话提供与目标进程相关的脱敏信息。[Get-NetTCPConnection](https://learn.microsoft.com/en-us/powershell/module/nettcpip/get-nettcpconnection)

```powershell
$oauthProxyPort = 7897
$oauthListeners = Get-NetTCPConnection -State Listen -LocalPort $oauthProxyPort
$oauthListeners | Select-Object LocalAddress, LocalPort, OwningProcess
$oauthListeners.OwningProcess | Sort-Object -Unique | ForEach-Object {
    Get-Process -Id $_ | Select-Object Id, ProcessName
}
```

如果日志停在网页授权且没有本地回调，根据该应用实际使用的方式查看它的回环端口或 Windows 默认应用的协议关联。浏览器成功页上的 URL 可能携带凭据，查看时不要转发完整地址。

## 在 PowerShell 对照连通性

从 Skill 根目录运行 `py -3 scripts/probe_google_token.py --proxy http://127.0.0.1:7897`。没有 `py` 启动器而有 Python 时，使用 `python`。没有 Python 时可直接用 `curl.exe`，以免 PowerShell 里的 `curl` 别名指向其他命令。把示例端口替换为本机已经确认的 HTTP 代理端口。

```powershell
$oauthTokenUrl = 'https://oauth2.googleapis.com/token'
$oauthProxyUrl = 'http://127.0.0.1:7897'
$oauthCurlArgs = @(
    '--disable', '--silent', '--show-error', '--connect-timeout', '5', '--max-time', '8',
    '--output', 'NUL', '--write-out', "http=%{http_code} proxy_connect=%{http_connect}`n",
    '--data', 'grant_type=authorization_code'
)
curl.exe @oauthCurlArgs --noproxy '*' $oauthTokenUrl
curl.exe @oauthCurlArgs --proxy $oauthProxyUrl --noproxy 'localhost,127.0.0.1,::1' $oauthTokenUrl
```

第一条绕开显式代理，仍受 Windows 路由、TUN 和 VPN 影响。若显式代理可达而客户端仍超时，先核对实际请求进程和目标，再测试应用级代理。

## 仅为一次启动带上代理

确认应用支持这些环境变量，并正常退出目标应用及其由自身启动的语言服务。把示例的 exe 路径和地址改成已核实的值。此写法兼容 Windows PowerShell 5.1 和 PowerShell 7，把变量传给新进程。[Microsoft ProcessStartInfo](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.processstartinfo.environmentvariables)

```powershell
$oauthExecutable = 'C:\Path\To\Antigravity.exe'
$oauthProxyUrl = 'http://127.0.0.1:7897'
$oauthStart = New-Object System.Diagnostics.ProcessStartInfo
$oauthStart.FileName = (Resolve-Path -LiteralPath $oauthExecutable -ErrorAction Stop).Path
$oauthStart.WorkingDirectory = Split-Path -Parent $oauthStart.FileName
$oauthStart.UseShellExecute = $false
$oauthStart.EnvironmentVariables['HTTPS_PROXY'] = $oauthProxyUrl
$oauthStart.EnvironmentVariables['HTTP_PROXY'] = $oauthProxyUrl
$oauthStart.EnvironmentVariables['NO_PROXY'] = 'localhost,127.0.0.1,::1'
[System.Diagnostics.Process]::Start($oauthStart) | Select-Object Id, ProcessName
```

验证新进程及其语言服务的实际连通性。如果确认应用仍未走代理，按现有代理客户端的 Windows TUN 或虚拟网卡设置做授权验证。变更后重新测试本机网络，到应用完成一次登录并重开。企业设备上沿用管理员允许的网络设置。

Windows 的端到端真实账号登录需要另外实机验证。Windows 自动化用例验证探测脚本和本机回环连接。
