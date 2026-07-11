# MajSoul Tools

这里放雀魂牌谱链接解析、下载入口和后续协议客户端。

当前主线不再依赖网页端 Tampermonkey 脚本。项目入口是：

```powershell
python scripts/download_majsoul_logs.py --input data/raw/paipu_links.txt
```

它会解析完整 paipu 链接或裸 paipu id，生成 manifest，并检查本地原始日志是否齐全。

后续 `--download` 会接入我们自己的协议客户端：

```text
雀魂 paipu 链接 -> 下载/导入原始牌谱 -> 转换为 mjai 日志 -> AI 检讨
```
