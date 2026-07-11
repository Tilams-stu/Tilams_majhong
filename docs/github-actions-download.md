# GitHub Actions 代跑下载

这是当前最适合替代境外 VPS 的办法。

## 目标

把 `data/raw/paipu_links.txt` 里的雀魂牌谱链接，在 GitHub Actions 的海外运行环境里批量转成：

```text
data/raw/logs/*.json
data/raw/paipu_manifest.csv
```

对应工作流文件：

```text
.github/workflows/majsoul-download.yml
```

## 需要准备

在仓库 Secrets 里至少放一组登录信息：

```text
MJSOUL_ACCOUNT / MJSOUL_PASSWORD
```

或者直接放：

```text
MJSOUL_ACCESS_TOKEN
```

可选项：

```text
MJSOUL_BASE
MJSOUL_GATEWAY
MJSOUL_HTTPS_PROXY
```

## 运行方式

1. 打开 GitHub 仓库。
2. 进入 `Actions`。
3. 选择 `Download Mahjong Soul logs`。
4. 点 `Run workflow`。

默认会读取：

```text
data/raw/paipu_links.txt
```

输出会作为 artifact 下载，名字默认是：

```text
majsoul-raw-logs
```

## 现在的判断

本地热点、Clash/TUN、旧的 `downloadlogs.user.js`、Majsoul Plus 都已经不稳。
如果网页 AI 工具真的是走 gateway，这条 Actions 线路就是目前最像“可用替换方案”的路。
