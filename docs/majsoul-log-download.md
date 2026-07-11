# 雀魂日志下载说明

`data/raw/paipu_links.txt` 里的链接只是牌谱入口，不能直接用于 Mortal 训练。训练需要完整本地日志文件。

## 当前推荐路线

1. 在浏览器里安装 Tampermonkey。
2. 安装 `mjai-reviewer` 官方文档提到的 `downloadlogs` 脚本。
3. 登录雀魂。
4. 打开 `data/raw/paipu_links.txt` 中任意一个牌谱链接。
5. 等牌谱加载完成后，按 `S` 下载日志。
6. 把下载的 `.json` 文件放到：

```text
data/raw/logs/
```

建议命名为对应 paipu id：

```text
data/raw/logs/260710-68e8d37d-37f9-40ec-ba03-dd14553eb4f2_a429766359.json
```

## 转换为训练数据

构建转换器：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_mjai_reviewer.ps1
```

转换本地日志：

```powershell
python scripts/convert_tenhou_logs_to_mjai.py
```

检查输出：

```powershell
python scripts/prepare_data.py --input data/mjai --output data/mjai --check-only
```

成功后应看到：

```text
data/mjai/<paipu_id>.json.gz
```

这些 `.json.gz` 就是 Mortal 训练入口要读取的数据。

## 注意

- 先下载 1 个日志做测试，不要一开始批量下载。
- 下载日志需要登录雀魂，建议使用小号或专门环境。
- `data/raw/logs/` 和 `data/mjai/` 默认不提交 GitHub。
- 如果下载出来的文件不能被转换脚本读取，先保留原文件，我们再根据格式补转换器。

