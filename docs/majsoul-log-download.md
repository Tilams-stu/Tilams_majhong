# 雀魂日志下载说明

`data/raw/paipu_links.txt` 里的链接只是牌谱入口，不能直接用于 Mortal 训练。训练需要完整本地日志文件。

## 当前结论

`downloadlogs` 油猴脚本是 `mjai-reviewer` 早期文档中推荐过的浏览器方案，但它依赖旧版雀魂页面里的 `app.NetAgent` / `GameMgr` 全局对象。

现在网页端雀魂已经是 WebGL/wasm 客户端，常见现象是：

```text
GameMgr/record_uuid is not ready
Cannot read properties of undefined (reading 'NetAgent')
```

这不是操作问题，而是脚本依赖的页面内部接口已经不存在或不再暴露。继续修油猴脚本收益很低。

## 推荐路线 A：Majsoul+ Save logs

`mjai-reviewer` 官方文档同时推荐过 Majsoul+ 的 `Save logs` 插件。这个路线更适合当前项目：先把牌谱保存成本地 `.json`，然后交给我们的转换脚本。

目标路径：

```text
data/raw/logs/
```

建议命名为对应 paipu id：

```text
data/raw/logs/260710-68e8d37d-37f9-40ec-ba03-dd14553eb4f2_a429766359.json
```

## 推荐路线 B：项目内置下载器

为了让我们自己的应用支持“输入雀魂 paipu 链接 -> 自动分析”，后续需要实现服务端下载器，而不是依赖油猴脚本。

大致工作：

1. 解析 `https://game.maj-soul.com/1/?paipu=...` 得到 paipu id。
2. 用雀魂协议登录一个专用小号。
3. 请求对应牌谱记录。
4. 保存为 `data/raw/logs/<paipu_id>.json`。
5. 调用现有转换脚本生成 `data/mjai/<paipu_id>.json.gz`。

当前项目已经有统一入口：

```powershell
python scripts/download_majsoul_logs.py --input data/raw/paipu_links.txt
```

它现在会完成：

1. 解析完整 paipu 链接或裸 paipu id。
2. 生成 `data/raw/paipu_manifest.csv`。
3. 检查 `data/raw/logs/<paipu_id>.json` 是否已经存在。

真正的协议下载入口也已经预留：

```powershell
python scripts/download_majsoul_logs.py --input data/raw/paipu_links.txt --download
```

首次使用前安装 Node 依赖：

```powershell
npm install --prefix tools/majsoul
```

然后复制本地环境文件：

```powershell
copy .env.example .env
```

在 `.env` 中填写：

```text
MJSOUL_BASE=https://game.maj-soul.com/1
MJSOUL_ACCOUNT=你的小号账号
MJSOUL_PASSWORD=你的小号密码
```

建议使用专门的小号。`.env` 已经被 `.gitignore` 忽略，不要提交 GitHub。

如果你以后拿到了 access token，也可以不用账号密码，改填：

```text
MJSOUL_ACCESS_TOKEN=...
```

旧版网页可以用 `GameMgr.Inst.access_token` 获取 token。新版网页如果没有 `GameMgr` 变量，可以尝试：

```text
tools/majsoul/browser-token-search.js
```

把这个文件内容复制到雀魂页面的 Console 执行。它会搜索当前页面的 `localStorage`、`sessionStorage` 和少量 `IndexedDB` 记录，并把候选项保存到：

```js
window.__majsoulTokenCandidates
```

本地复制某个候选值：

```js
copy(window.__majsoulTokenCandidates[0].value)
```

## 旧路线 C：Tampermonkey downloadlogs

不推荐继续投入，只作为历史备选记录。

```text
https://gist.githubusercontent.com/Equim-chan/875a232a2c1d31181df8b3a8704c3112/raw/a0533ae7a0ab0158ca9ad9771663e94b82b61572/downloadlogs.js
```

我们曾经临时修过一个本地脚本，让它避免 `GameMgr` 报错，也能从手动粘贴的 paipu URL 中解析牌谱 ID。但如果控制台出现：

```text
app.NetAgent is not available
```

就说明当前网页端雀魂已经不能走这个浏览器脚本方案。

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
