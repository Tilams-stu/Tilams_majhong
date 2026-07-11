# 数据格式说明

## 训练数据目标格式

Mortal 训练数据优先使用 gzip 压缩的 mjai 日志：

```text
data/mjai/**/*.json.gz
```

文件内部是 JSON Lines：

```text
{"type":"start_game",...}
{"type":"start_kyoku",...}
{"type":"tsumo",...}
{"type":"dahai",...}
...
```

也就是每一行一个完整 JSON 对象。

## 原始数据目录

```text
data/raw/
```

用于放从雀魂、牌谱屋、浏览器脚本或其他工具导出的原始牌谱。这里的内容默认不提交 Git。

当前约定：

```text
data/raw/paipu_links.txt       每行一个雀魂 paipu 链接
data/raw/paipu_manifest.csv    本地生成的链接清单，不提交
data/raw/logs/*.json           浏览器脚本下载的本地完整日志，不提交
data/raw/mjai_tmp/*.json       转换过程中的临时 mjai JSONL，不提交
```

## 转换后数据目录

```text
data/mjai/
```

用于放已经整理好的 `.json.gz` 训练数据。这里的内容默认不提交 Git。

## 样例数据目录

```text
data/samples/
```

只放少量、可公开、用于测试脚本格式的小样例。

## 第一阶段数据策略

第一阶段不要急着自动抓取雀魂链接，先手动准备少量完整牌谱，确认：

1. 能保存原始日志。
2. 能转换或整理为 JSON Lines。
3. 能 gzip 压缩为 `.json.gz`。
4. Mortal dataloader 能读取。

链接校验：

```powershell
python scripts/validate_paipu_links.py
```

本地日志转换：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_mjai_reviewer.ps1
python scripts/convert_tenhou_logs_to_mjai.py
```

雀魂日志下载说明见：

```text
docs/majsoul-log-download.md
```
