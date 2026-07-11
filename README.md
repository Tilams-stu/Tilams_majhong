# Tilams_majhong

一个面向“自己训练、自己调用、自己展示”的麻将 AI 应用项目。

第一版目标不是训练出高强度模型，而是跑通完整闭环：

```text
牌谱数据 -> mjai 训练数据 -> Mortal 小模型 -> 本地推理 -> 后端 API -> 前端展示
```

## 当前阶段

项目正在执行第 0、1 阶段：

1. 仓库初始化与项目骨架。
2. 本地开发环境检查。
3. 准备接入开源项目 Mortal 与 mjai-reviewer。

详细计划见：

- [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/data-format.md](docs/data-format.md)
- [docs/majsoul-log-download.md](docs/majsoul-log-download.md)
- [docs/proxy-github.md](docs/proxy-github.md)

## 开源项目依赖方向

本项目会借助这些开源项目：

- [Equim-chan/Mortal](https://github.com/Equim-chan/Mortal)：麻将 AI 训练与推理核心。
- [Equim-chan/mjai-reviewer](https://github.com/Equim-chan/mjai-reviewer)：牌谱检讨、牌谱转换与在线工具参考。

Mortal 使用 AGPL-3.0-or-later 许可证。个人本地研究压力较小；如果未来公开部署或商业使用，需要处理对应开源协议义务。

## 目录结构

```text
data/raw/          原始牌谱，本地保存，不提交
data/mjai/         Mortal 训练数据，本地保存，不提交
data/samples/      少量样例，可提交
engine/mortal/     Mortal 源码位置
engine/configs/    小模型配置
engine/models/     训练输出模型，本地保存，不提交
scripts/           环境检查、数据准备、训练、推理脚本
server/            后端 API
web/               前端应用
tools/             雀魂下载、reviewer 集成等工具
docs/              项目文档
```

## 快速开始

加载 D 盘本地环境，避免大依赖默认写入 C 盘：

```powershell
. .\scripts\use_local_env.ps1
```

先检查环境：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/check_env.ps1
```

整理数据：

```powershell
python scripts/validate_paipu_links.py --input data/raw/paipu_links.txt
python scripts/prepare_data.py --input data/raw --output data/mjai --check-only
```

构建本地牌谱转换器：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_mjai_reviewer.ps1
```

把下载好的本地日志转换为 Mortal 训练数据：

```powershell
python scripts/convert_tenhou_logs_to_mjai.py
```

拉取开源依赖：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/fetch_open_source.ps1 -UseProxy
```

构建 Mortal 的 Rust/Python 扩展：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_libriichi.ps1
```

后续训练入口：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/train_grp.ps1
powershell -ExecutionPolicy Bypass -File scripts/train_mortal.ps1
```
