# 开发路线图

## 阶段 0：仓库初始化

目标：建立项目骨架，可以正常提交到 GitHub。

验收：

- `.gitignore` 完成
- `README.md` 完成
- `docs/PROJECT_PLAN.md` 完成
- 基础目录完成
- Git 远程仓库配置完成

## 阶段 1：环境检查

目标：知道当前机器能否训练或运行 Mortal。

验收：

- `scripts/check_env.ps1` 能检查 Python、Git、Rust、Node、NVIDIA/CUDA、PyTorch
- 清楚哪些依赖缺失

当前环境约定：

- 优先使用 `D:\Anaconda\python.exe`
- 通过 `scripts/use_local_env.ps1` 将 Rust 的 `RUSTUP_HOME` / `CARGO_HOME` 指向项目目录
- 尽量避免大依赖写入 C 盘

## 阶段 2：Mortal 集成

目标：把 `Equim-chan/Mortal` 接入 `engine/mortal/`。

验收：

- Mortal 源码在本地
- Python 依赖可安装
- Rust 扩展可编译或导入
- 小模型配置可被 Mortal 读取

当前实现约定：

```text
engine/vendor/Mortal
engine/vendor/mjai-reviewer
```

通过 `scripts/fetch_open_source.ps1` 拉取，避免把开源仓库源码和本项目自写代码混在同一层。

## 阶段 3：数据管线

目标：能把少量牌谱整理为 Mortal 可读取的 `.json.gz`。

验收：

- 数据检查脚本能扫描 JSON/JSONL/GZIP
- 能生成训练目录
- Mortal dataloader 能读取

## 阶段 4：最小模型训练

目标：训练出自己的 `grp.pth` 和 `mortal.pth`。

验收：

- GRP 训练完成
- Mortal 主模型训练完成
- 模型文件写入 `engine/models/`

## 阶段 5：推理闭环

目标：输入一段 mjai 事件流，模型输出动作。

验收：

- `scripts/infer_once.py` 能加载模型并调用 Mortal
- 命令行能看到 JSON 动作输出

## 阶段 6：本地应用 MVP

目标：网页上传牌谱，后端调用 AI，前端展示结果。

验收：

- FastAPI 后端启动
- 前端页面启动
- 上传样例牌谱后能返回模型输出

## 阶段 7：雀魂链接接入

目标：输入 `game.maj-soul.com/?paipu=...` 后自动分析。

验收：

- 后端能解析牌谱链接
- 能下载或导入原始牌谱
- 能转换为内部日志
- 能生成检讨结果
