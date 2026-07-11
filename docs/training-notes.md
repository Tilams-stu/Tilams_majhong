# 训练记录

本文件用于记录每次训练的配置、数据量、模型输出和问题。

## 训练记录模板

```text
日期：
阶段：GRP / Mortal
配置文件：
数据目录：
牌谱数量：
设备：CPU / CUDA
batch size：
训练时长：
输出模型：
结果摘要：
遇到的问题：
下一步：
```

## 2026-07-11 环境集成记录

阶段：Mortal 环境集成

结果：

- 使用 `D:\Anaconda\python.exe` 作为项目 Python，版本 3.12.4。
- 使用项目本地 `.rustup` / `.cargo`，避免 Rust toolchain 下载到 C 盘。
- 安装 Rust GNU toolchain：`stable-x86_64-pc-windows-gnu`，版本 1.97.0。
- 安装 Python 依赖：`tensorboard`、`torch==2.13.0+cpu`。
- 构建 Mortal 的 Rust/Python 扩展 `libriichi.pyd` 成功。
- 验证 `import libriichi, train_grp, train, mortal` 成功。

注意：

- 当前机器未检测到 NVIDIA/CUDA，先使用 CPU 做最小链路验证。
- Cargo 在沙箱内访问 registry 会触发 Windows schannel 错误，外部权限执行后正常。
- Cargo 依赖源使用项目本地 `.cargo/config.toml` 中的 sparse 镜像。

下一步：

- 准备少量 `.json.gz` mjai 训练数据。
- 运行 GRP 训练入口，确认能进入数据读取阶段。
- 再运行 Mortal 主训练入口。

## 2026-07-11 数据准备入口记录

已准备：

- `data/raw/paipu_links.txt` 中有 20 个雀魂 paipu 链接。

当前结论：

- `mjai-reviewer` 本地版本不能直接用雀魂链接下载日志。
- 官方推荐本地路线是登录雀魂，打开牌谱后用 Tampermonkey `downloadlogs` 或 Majsoul+ 保存完整日志。
- 下载后的日志应放入 `data/raw/logs/`，再转成 `data/mjai/*.json.gz`。

下一步：

- 构建 `mjai-reviewer`。
- 下载至少 1 个完整本地日志到 `data/raw/logs/`。
- 运行 `scripts/convert_tenhou_logs_to_mjai.py` 做首个转换验证。
