# GitHub 与 Clash 代理说明

当前机器访问 GitHub 可能需要 Clash/VPN，端口：

```text
127.0.0.1:7897
```

## 单次命令使用代理

```powershell
git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 clone https://github.com/Tilams-stu/Tilams_majhong.git
```

```powershell
git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 push origin main
```

## 当前仓库设置代理

```powershell
git config http.proxy http://127.0.0.1:7897
git config https.proxy http://127.0.0.1:7897
```

取消代理：

```powershell
git config --unset http.proxy
git config --unset https.proxy
```

## 计划中的远程仓库

```text
https://github.com/Tilams-stu/Tilams_majhong.git
```

