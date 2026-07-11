# Tilams_majhong 项目开发总纲

最后更新：2026-07-11

## 1. 项目定位

`Tilams_majhong` 的目标不是第一版就训练出很强的麻将 AI，而是先做出一套属于自己的麻将 AI 应用闭环：

```text
牌谱来源
-> 数据整理与转换
-> 训练自己的 Mortal 形态模型
-> 本地推理
-> 后端服务封装
-> 前端应用展示
```

第一版允许模型很弱。只要能从自己的数据训练出 `grp.pth` 和 `mortal.pth`，并且能被本地应用调用，就算阶段性成功。

长期目标是做成类似在线 AI 检讨工具的体验：

```text
输入雀魂/天凤牌谱链接
-> 自动解析牌谱
-> 调用自己的 AI 模型
-> 输出每巡推荐、差异分析、简单检讨报告
```

## 2. 核心原则

1. 先跑通闭环，再追求强度。
2. 先支持本地日志上传，再支持牌谱链接自动下载。
3. 训练数据、模型权重、大型中间文件不提交到 GitHub。
4. 代码、配置模板、文档、少量样例数据可以提交。
5. Mortal 是 AGPL-3.0-or-later 许可证；如果未来公开部署或商业使用，需要认真处理开源协议义务。

## 3. 技术选型

### 3.1 AI 核心

- 基础项目：`Equim-chan/Mortal`
- 模型形态：小规模 Mortal 模型
- 训练框架：Python + PyTorch
- 麻将环境与数据解析：Mortal 内部 Rust 扩展 `libriichi`
- 输入输出协议：`mjai` JSON 事件流

### 3.2 后端

- 推荐：Python FastAPI
- 第一版调用方式：后端通过 `subprocess` 调用 Mortal 推理脚本
- 后续优化：将模型常驻内存，做成长期运行的推理服务，减少每次启动模型的开销

### 3.3 前端

- 推荐：React + Vite
- 第一版页面：
  - 上传本地牌谱/选择样例
  - 选择玩家视角
  - 点击分析
  - 展示 AI 输出动作和简单差异结果
- 后续页面：
  - 输入雀魂 `paipu` 链接
  - 可视化牌局进程
  - 每巡推荐牌
  - 危险度、进攻/防守倾向、评分曲线

### 3.4 数据格式

训练数据优先使用 Mortal 支持的 gzip 压缩 mjai 日志：

```text
*.json.gz
```

内部内容应为 newline-delimited JSON，也就是每一行一个 mjai 事件。

## 4. 建议仓库结构

```text
Tilams_majhong/
  README.md
  .gitignore

  docs/
    PROJECT_PLAN.md
    roadmap.md
    data-format.md
    training-notes.md
    proxy-github.md

  data/
    raw/
    mjai/
    samples/

  engine/
    mortal/
    configs/
      mortal-small.toml
      grp-small.toml
    models/

  scripts/
    check_env.ps1
    prepare_data.py
    train_grp.ps1
    train_mortal.ps1
    infer_once.py

  server/
    app/
    requirements.txt

  web/
    app/

  tools/
    majsoul/
    reviewer/
```

### 4.1 不提交的内容

这些目录默认应该加入 `.gitignore`：

```text
data/raw/
data/mjai/
engine/models/
*.pth
*.pt
*.onnx
*.json.gz
__pycache__/
.venv/
node_modules/
dist/
```

### 4.2 可以提交的内容

```text
README.md
docs/
scripts/
server/
web/
engine/configs/
data/samples/
```

`data/samples/` 只放少量可公开、体积极小、用于测试格式的样例。

## 5. 数据路线

### 5.1 第一版：手动数据路线

第一版不优先做全自动抓取。先用稳定方式拿到少量完整牌谱日志：

```text
雀魂/牌谱屋复制牌谱入口
-> 打开雀魂牌谱
-> 使用脚本或工具下载原始日志
-> 整理为 mjai JSONL
-> 压缩为 .json.gz
-> 放入 data/mjai/
-> Mortal dataloader 读取
```

这样做的好处是减少早期不确定性，先把训练和推理跑通。

### 5.2 第二版：牌谱链接路线

在模型训练和本地应用闭环跑通后，再支持：

```text
输入 https://game.maj-soul.com/1/?paipu=...
-> 后端下载/解析雀魂牌谱
-> 转换成内部格式
-> 调用 AI 检讨
```

这一阶段会涉及登录态、雀魂资源访问、牌谱格式解析、网站限制等问题，适合放在模型闭环之后。

### 5.3 牌谱屋的作用

牌谱屋如：

```text
https://amae-koromo.sapk.ch/player/13054493/9
```

可以作为牌谱发现与复制入口。它能复制出类似：

```text
https://game.maj-soul.com/1/?paipu=250803-7e2cdd58-0850-4922-bec0-f62deb867898_a11902594
```

这类链接适合后续自动导入功能使用。但训练时不能只保存 URL，最终必须拿到完整牌局日志。

## 6. Mortal 训练路线

Mortal 训练通常分两步：

```text
1. 训练 GRP，得到 grp.pth
2. 训练 Mortal 主模型，得到 mortal.pth
```

第一版可以采用很小的网络，目标是跑通，不是强度。

### 6.1 小模型建议

主模型可以从类似配置开始：

```toml
[resnet]
conv_channels = 32
num_blocks = 4
```

GRP 可以从类似配置开始：

```toml
[grp.network]
hidden_size = 32
num_layers = 1
```

训练参数可以保守设置：

```toml
[control]
device = 'cuda:0'
batch_size = 32
save_every = 100
test_every = 999999999
enable_amp = false

[dataset]
globs = ['D:/Desktop/majhong/Mortal/data/mjai/**/*.json.gz']
file_index = 'D:/Desktop/majhong/Mortal/data/file_index.pth'
file_batch_size = 5
num_workers = 0
num_epochs = 1
```

如果没有可用 CUDA，可以先用 CPU 检查代码和数据，但真正训练建议使用 NVIDIA GPU。

## 7. 开发阶段与验收标准

### 阶段 0：仓库初始化

目标：

```text
建立项目骨架，能推送到 GitHub 仓库 Tilams-stu/Tilams_majhong。
```

任务：

- 创建目录结构
- 写 `.gitignore`
- 写 `README.md`
- 写 `docs/PROJECT_PLAN.md`
- 写 GitHub + Clash 代理说明

验收：

- 本地仓库结构清晰
- 能成功 commit
- 能通过 Clash 7897 代理 push 到 GitHub

### 阶段 1：环境检查

目标：

```text
确认当前机器能否训练或至少能跑通 Mortal 代码。
```

任务：

- 写 `scripts/check_env.ps1`
- 检查 Python
- 检查 Rust/Cargo
- 检查 Git
- 检查 Node.js
- 检查 CUDA/NVIDIA 驱动
- 检查 PyTorch CUDA 可用性

验收：

- 脚本能输出环境报告
- 明确哪些依赖已满足，哪些需要安装

### 阶段 2：Mortal 集成

目标：

```text
把 Mortal 集成到项目中，并准备小模型配置。
```

任务：

- 拉取或加入 Mortal 源码
- 编译/安装 Mortal 所需 Python 与 Rust 扩展
- 准备 `engine/configs/mortal-small.toml`
- 准备模型输出目录 `engine/models/`

验收：

- Mortal 相关 Python 文件可以正常 import
- Rust 扩展可用
- 小配置文件路径正确

### 阶段 3：数据管线

目标：

```text
把少量牌谱整理成 Mortal 可读取的 .json.gz 数据。
```

任务：

- 明确原始牌谱放入 `data/raw/`
- 转换后的 mjai 日志放入 `data/mjai/`
- 写 `scripts/prepare_data.py`
- 支持检查 JSONL 基本格式
- 支持 gzip 压缩
- 支持统计牌谱数量和事件数量

验收：

- 放入少量牌谱后，脚本能生成 `.json.gz`
- Mortal dataloader 能读取这些文件

### 阶段 4：训练最小模型

目标：

```text
训练出属于自己的 grp.pth 和 mortal.pth。
```

任务：

- 写 `scripts/train_grp.ps1`
- 写 `scripts/train_mortal.ps1`
- 先运行 GRP 训练
- 再运行 Mortal 主模型训练

验收：

- `engine/models/grp.pth` 存在
- `engine/models/mortal.pth` 存在
- 训练日志保存在本地

### 阶段 5：推理闭环

目标：

```text
给模型喂一段 mjai 事件流，模型能输出动作。
```

任务：

- 写 `scripts/infer_once.py`
- 输入本地样例牌谱或局面
- 输出 Mortal 推荐动作 JSON

验收：

- 命令行能看到 AI 输出动作
- 确认模型文件可以被加载

### 阶段 6：本地应用 MVP

目标：

```text
做出一个可用的本地网页应用。
```

任务：

- 创建 FastAPI 后端
- 创建前端页面
- 支持上传日志或选择样例
- 后端调用推理脚本
- 前端展示输出结果

验收：

- 本地打开网页
- 上传/选择牌谱
- 点击分析
- 页面显示 AI 推荐结果

### 阶段 7：牌谱链接接入

目标：

```text
支持输入雀魂 paipu 链接并自动分析。
```

任务：

- 研究雀魂牌谱下载方式
- 研究登录态或下载脚本
- 接入 mjai-reviewer 或自写转换工具
- 后端支持 `paipu` URL

验收：

- 输入雀魂牌谱链接
- 自动生成可分析日志
- 页面输出检讨结果

## 8. GitHub 与 Clash 代理说明

用户当前访问 GitHub 可能需要 VPN/Clash，端口为：

```text
127.0.0.1:7897
```

如果普通 `git clone` / `git push` 网络失败，可以使用单次代理命令：

```powershell
git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 clone https://github.com/Tilams-stu/Tilams_majhong.git
```

推送时可使用：

```powershell
git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 push origin main
```

也可以为当前仓库单独设置代理：

```powershell
git config http.proxy http://127.0.0.1:7897
git config https.proxy http://127.0.0.1:7897
```

取消代理：

```powershell
git config --unset http.proxy
git config --unset https.proxy
```

## 9. 第一版成功标准

第一版不看模型强度，只看闭环是否完成：

```text
1. 仓库结构清晰
2. 能准备训练数据
3. 能训练出自己的模型文件
4. 能本地推理
5. 有一个应用界面能调用它
```

当这 5 条完成后，项目就从“想法”变成了“自己的麻将 AI 应用雏形”。

## 10. 后续增强方向

模型方向：

- 增加训练牌谱数量
- 扩大网络规模
- 增大 batch size
- 延长训练时间
- 加入更好的评估集
- 做模型版本管理

应用方向：

- 支持雀魂链接自动导入
- 支持天凤链接
- 支持多玩家视角
- 支持每巡推荐展示
- 支持危险度或防守提示
- 支持牌局时间线
- 支持生成完整 HTML/PDF 检讨报告

工程方向：

- 后端模型常驻
- 异步任务队列
- 训练日志可视化
- 数据集管理界面
- Docker 部署
- 云端 GPU 训练支持

## 11. 下一步建议

下一步优先执行：

```text
阶段 0：仓库初始化
阶段 1：环境检查
```

具体动作：

1. 初始化 Git 仓库或拉取 GitHub 空仓库。
2. 写 `.gitignore`、`README.md`、基础目录。
3. 写 `scripts/check_env.ps1`。
4. 检查 Python、Rust、CUDA、PyTorch、Node。
5. 确认 Mortal 能否在当前机器上集成。

确认这些无误后，再进入 Mortal 集成与第一批数据准备。
