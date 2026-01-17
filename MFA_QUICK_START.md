# 快速开始：SharePoint Online MFA 登录下载

## 🚀 三行命令启动

```powershell
cd e:\Development\Experiment_Project\WebGetterCC1
.venv\Scripts\pip install msal
.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200
```

## 📱 发生了什么？

1️⃣ **浏览器自动打开** - 您会看到 Microsoft 登录页面

2️⃣ **输入您的工作账户** - 例如: `ychan@globalscc.sharepoint.com` 或 `schk\ychan`

3️⃣ **完成 MFA** - 在您的手机/邮箱中查看验证码

4️⃣ **浏览器自动关闭** - 脚本接收令牌开始下载

5️⃣ **自动下载** - 所有找到的文件保存到 `./downloads/` 文件夹

## 📊 预期结果

```
2026-01-17 12:00:00 - INFO - SharePoint Online 交互式下载器 (支持 MFA)
2026-01-17 12:00:00 - INFO - 📋 步骤 1: 初始化认证...
2026-01-17 12:00:00 - INFO - 🔐 步骤 2: 获取访问令牌...
2026-01-17 12:00:00 - INFO - 📲 浏览器将打开，请在浏览器中完成登录
2026-01-17 12:00:00 - INFO - ⚠️ 如果需要 MFA，请按照提示完成多因素认证

[浏览器打开...]

2026-01-17 12:00:05 - INFO - ✓ 成功获得访问令牌
2026-01-17 12:00:05 - INFO - 📡 步骤 3: 连接 SharePoint Online...
2026-01-17 12:00:05 - INFO - ✓ 已连接: https://globalscc.sharepoint.com/sites/scc1
2026-01-17 12:00:05 - INFO - 🕷️ 步骤 4: 开始递归爬取 (最多 200 页)...

[爬取网站...]

2026-01-17 12:00:30 - INFO - 爬取完成!
2026-01-17 12:00:30 - INFO - ✓ 已访问: 45 页
2026-01-17 12:00:30 - INFO - 📄 发现文档: 324 个
2026-01-17 12:00:30 - INFO - 💾 步骤 5: 下载所有找到的文件...

[下载文件...]

2026-01-17 12:02:00 - INFO - ✓ 成功: 324
2026-01-17 12:02:00 - INFO - ✗ 失败: 0
2026-01-17 12:02:00 - INFO - 💾 保存位置: E:\Development\Experiment_Project\WebGetterCC1\downloads
```

## 🎯 常用命令

| 需求 | 命令 |
|------|------|
| **快速爬取** | `.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 100` |
| **深度爬取** | `.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 500` |
| **只下载首页** | `.venv\Scripts\python.exe downloader_interactive.py --download-all` |
| **查看详细日志** | `.venv\Scripts\python.exe downloader_interactive.py --crawl --verbose` |
| **用其他账户** | `.venv\Scripts\python.exe downloader_interactive.py --clear-cache` (然后重新运行) |

## 🔑 关键要点

✅ **首次运行**: 需要完成 MFA  
✅ **后续运行**: 使用缓存，无需重新登录  
✅ **更换账户**: 使用 `--clear-cache` 清除缓存  
✅ **文件保存**: `./downloads/` 文件夹  
✅ **日志记录**: `./logs/downloader.log`  

## ⚠️ 如果出现问题

### 浏览器没有打开
- ✅ 解决: 检查防火墙，手动打开浏览器访问提示的 URL

### MSAL 未安装
```powershell
.venv\Scripts\pip install msal -U
```

### 访问被拒绝 (403)
- ✅ 原因: 权限不足
- ✅ 解决: 联系 SharePoint 管理员

### 其他问题
查看完整日志:
```powershell
cat ./logs/downloader.log
```

## 📚 详细文档

查看完整指南: [INTERACTIVE_AUTH_GUIDE.md](INTERACTIVE_AUTH_GUIDE.md)
