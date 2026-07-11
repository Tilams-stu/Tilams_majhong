# GitHub Actions 下载雀魂日志逐步操作

目标：

```text
data/raw/paipu_links.txt
-> GitHub Actions overseas runner
-> data/raw/logs/*.json
```

## 1. 提交需要的文件

需要提交到 GitHub：

```text
.github/workflows/majsoul-download.yml
docs/github-actions-download.md
docs/github-actions-step-by-step.md
docs/2026-07-12-majsoul-actions-handoff.md
data/raw/paipu_links.txt
.gitignore
```

不要提交：

```text
.env
data/raw/logs/*.json
data/mjai/*.json.gz
engine/models/*
```

本地命令：

```powershell
git add .github/workflows/majsoul-download.yml docs/github-actions-download.md docs/github-actions-step-by-step.md docs/2026-07-12-majsoul-actions-handoff.md data/raw/paipu_links.txt .gitignore
git commit -m "ci: add majsoul log download workflow"
git push origin main
```

如果 push 失败，可以按 `docs/proxy-github.md` 使用 Clash 代理。

## 2. 设置 GitHub Secrets

在 GitHub 仓库页面进入：

```text
Settings -> Secrets and variables -> Actions -> New repository secret
```

至少添加一组：

```text
MJSOUL_ACCOUNT
MJSOUL_PASSWORD
```

或者：

```text
MJSOUL_ACCESS_TOKEN
```

建议用雀魂小号。

## 3. 运行工作流

进入：

```text
Actions -> Download Mahjong Soul logs -> Run workflow
```

默认参数不用改：

```text
input_path: data/raw/paipu_links.txt
output_dir: data/raw/logs
manifest_path: data/raw/paipu_manifest.csv
artifact_name: majsoul-raw-logs
```

点击绿色 `Run workflow`。

## 4. 下载结果

运行结束后，点进那次 workflow run。

页面底部找到：

```text
Artifacts
```

下载：

```text
majsoul-raw-logs
```

解压后放回本地项目：

```text
data/raw/logs/
data/raw/paipu_manifest.csv
```

## 5. 成功和失败判断

成功时 artifact 里应该有：

```text
data/raw/logs/<paipu_id>.json
```

如果日志里出现：

```text
Missing input file: data/raw/paipu_links.txt
```

说明 `paipu_links.txt` 没有提交到 GitHub。

如果日志里出现：

```text
Set MJSOUL_ACCESS_TOKEN or MJSOUL_ACCOUNT/MJSOUL_PASSWORD
```

说明 Secrets 没设置，或者名字写错。

如果还是：

```text
gateway timeout
Unexpected server response: 504
```

说明 GitHub runner 这条网络也没有打通雀魂 gateway，需要换自建 VPS 或另一个 runner 环境。

## 6. 成功后的下一步

拿到 raw JSON 后，本地继续转训练格式：

```powershell
python scripts/convert_tenhou_logs_to_mjai.py
python scripts/prepare_data.py --input data/mjai --output data/mjai --check-only
```

然后再训练弱模型或 Mortal 小模型。
