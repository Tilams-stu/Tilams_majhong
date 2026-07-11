# 2026-07-12 Mahjong Soul 下载交接

当前目标还是同一个：

```text
data/raw/paipu_links.txt
-> data/raw/logs/*.json
-> data/mjai/*.json.gz
```

## 已确认

- 本机热点、Clash/TUN、旧 `downloadlogs.user.js`、Majsoul Plus 都不稳定。
- `gateway-v2` 仍然超时，`gateway-cdn` 仍然返回 504。
- 牌谱屋和 mjai.ekyu 只能做辅助校验，不能直接当原始日志下载后端。

## 已新增

- GitHub Actions 下载工作流：

```text
.github/workflows/majsoul-download.yml
```

- 对应说明：

```text
docs/github-actions-download.md
```

## 运行条件

仓库 Secrets 至少要有一组：

```text
MJSOUL_ACCOUNT / MJSOUL_PASSWORD
```

或者：

```text
MJSOUL_ACCESS_TOKEN
```

## 下一步

先把这个 Actions 跑起来，确认云端能不能真正拿到 raw JSON。
如果能拿到，再接 `scripts/convert_tenhou_logs_to_mjai.py` 走训练格式转换。

## GitHub Actions 第一次运行

第一次运行已经能进入下载脚本，但失败在本地旧下载器代码：

```text
TypeError: Cannot read properties of undefined (reading 'map')
tools/majsoul/tensoul/server_config.js
```

这不是 Secrets 页面问题，也不是 workflow 页面问题。
原因是 GitHub 上的下载器还没有提交本地对新版 `config.json` / gateway 字段的兼容代码。

修复后需要提交并推送：

```text
tools/majsoul/fetch_tenhou_log.js
tools/majsoul/tensoul/client.js
tools/majsoul/tensoul/server_config.js
```

然后在 GitHub Actions 页面点 `Re-run jobs`。

## GitHub Actions 第二次运行

第二次运行已通过 Secrets 和新版 `config.json` 解析，但失败在 HTTP 服务发现请求超时：

```text
Error: Response timeout of 15000ms exceeded
```

处理：

- workflow 设置 `MJSOUL_TIMEOUT_MS=45000`。
- 下载器优先选择 `config.json` 里的直连 gateway，而不是先访问服务发现 HTTP URL。

如果后续仍然失败，并且错误变成 websocket timeout / 504，才说明 GitHub runner 到雀魂 gateway 的网络也不通。

## GitHub Actions 第三次运行

第三次运行显示：

```text
using wss://contest-gate-202411.maj-soul.com/client
login triggered
UnhandledPromiseRejection: [object Object]
```

这说明 Actions 已经能连到一个 websocket，但自动选择到了 `contest-gate`，不是普通 lobby / replay 下载 gateway。

处理：

- 下载器过滤 `contest-gate`，只优先选择 hostname 或 path 含 `gateway` 的 lobby gateway。
- 登录失败时打印 JSON 化错误，避免只显示 `[object Object]`。
- workflow 增加可选 `gateway` 输入框，必要时可手动填：

```text
wss://gateway-v2.maj-soul.com:5101
```
