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

