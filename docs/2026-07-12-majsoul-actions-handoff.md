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
