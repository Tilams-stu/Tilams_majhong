# 本地环境约定

为了尽量避免把大依赖下载到 C 盘，本项目优先使用 D 盘环境：

```text
Python: D:\Anaconda\python.exe
Rustup executable: D:\Desktop\Software\Rust\.cargo\bin\rustup.exe
Project Rust home: D:\Desktop\majhong\Mortal\.rustup
Project Cargo home: D:\Desktop\majhong\Mortal\.cargo
Project pip cache: D:\Desktop\majhong\Mortal\.mortal-env\pip-cache
Project temp: D:\Desktop\majhong\Mortal\.mortal-env\temp
```

每次打开新的 PowerShell 后，先执行：

```powershell
. .\scripts\use_local_env.ps1
```

注意开头有一个点和空格，表示把环境变量加载到当前 PowerShell 会话。

## Rust

执行本地环境脚本后，再安装 Rust toolchain：

```powershell
rustup toolchain install stable-x86_64-pc-windows-msvc
rustup default stable-x86_64-pc-windows-msvc
```

这样 toolchain 会进入项目目录下的 `.rustup`，不会使用默认的 `C:\Users\...\ .rustup`。

当前 Windows/MSYS2 构建路线优先使用 GNU toolchain：

```powershell
rustup toolchain install stable-x86_64-pc-windows-gnu --profile minimal
rustup default stable-x86_64-pc-windows-gnu
```

构建 Mortal 扩展：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_libriichi.ps1
```

`scripts/use_local_env.ps1` 会自动写入项目本地 Cargo 配置：

```text
D:\Desktop\majhong\Mortal\.cargo\config.toml
```

该配置使用 sparse 镜像源，避免 crates.io 完整 Git index 太慢。

## Python

当前使用：

```text
D:\Anaconda\python.exe
```

Mortal 基础依赖：

```powershell
python -m pip install tqdm toml tensorboard
```

PyTorch 需要按机器选择：

CPU 版本：

```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

如果以后换到 NVIDIA GPU 机器，应安装与 CUDA/驱动匹配的 PyTorch 版本。
