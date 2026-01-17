# 🚀 快速参考卡

## 🎯 一句话总结
使用 MFA 登录 SharePoint Online 并自动下载所有文件

## 📱 三步启动

```powershell
# 1️⃣ 安装库 (首次)
.venv\Scripts\pip install msal

# 2️⃣ 运行脚本 (会打开浏览器)
.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200

# 3️⃣ 浏览器中: 输入用户名 → 输入密码 → 输入 MFA 验证码 ✅
```

## 📊 命令速查表

| 需求 | 命令 |
|------|------|
| 爬取 200 页 | `--crawl --max-pages 200` |
| 爬取 500 页 | `--crawl --max-pages 500` |
| 只下载首页 | `--download-all` |
| 详细日志 | `--crawl --verbose` |
| 切换账户 | `--clear-cache` |
| 自定义 URL | `--url "https://..."` |

## 🌐 MFA 流程 (3-5 分钟)

```
脚本启动
  ↓
浏览器打开 Microsoft 登录页
  ↓
输入: 用户名
  ↓
输入: 密码
  ↓
选择验证方式 (手机 SMS / APP / 邮件)
  ↓
输入: 验证码
  ↓
浏览器自动关闭
  ↓
脚本开始下载 ✅
```

## 💾 文件保存位置

```
./downloads/
  ├── Document_001.pdf
  ├── Report_002.xlsx
  ├── Guide_003.docx
  └── ... (所有下载的文件)
```

## 📖 文档速查

| 文档 | 内容 | 何时阅读 |
|------|------|---------|
| `MFA_QUICK_START.md` | 快速开始 | **首先阅读** ⭐ |
| `INTERACTIVE_AUTH_GUIDE.md` | 详细指南 | 遇到问题时 |
| `UI_FLOW_VISUALIZATION.md` | 流程图 | 想了解细节 |
| `MFA_IMPLEMENTATION_SUMMARY.md` | 技术总结 | 技术背景 |

## 🔧 常见问题速解

| 问题 | 解决 |
|------|------|
| MSAL 未安装 | `.venv\Scripts\pip install msal` |
| 浏览器没打开 | 手动打开脚本输出的 URL |
| MFA 验证失败 | 检查手机/邮箱，重试或选择其他方式 |
| 想用不同账户 | `.venv\Scripts\python.exe downloader_interactive.py --clear-cache` |
| 下载失败 | 查看 `./logs/downloader.log` |

## ⏱️ 时间消耗

| 步骤 | 时间 |
|------|------|
| 安装 MSAL | 1-2 分钟 |
| 首次 MFA 登录 | 3-5 分钟 |
| 爬取 100 页 | 5-10 分钟 |
| 下载 300 文件 | 10-15 分钟 |
| **总计 (首次)** | **20-30 分钟** |
| **后续运行 (无 MFA)** | **15-25 分钟** |

## 📊 预期结果

```
成功的话，您会看到:

✓ 成功获得访问令牌
✓ 已连接 SharePoint Online
✓ 爬取完成! 页面已访问: 45
✓ 发现文档: 324 个
[下载中...]
✓ 成功: 324
✓ 保存位置: E:\...\downloads

失败的话，您会看到:

✗ 获取访问令牌失败: ...
✗ 连接失败: ...
✗ 错误: ...

→ 查看 ./logs/downloader.log
```

## 🎯 成功标志

✅ 脚本运行无错误  
✅ 浏览器打开登录页  
✅ 成功输入 MFA 验证码  
✅ 浏览器自动关闭  
✅ 控制台显示"爬取完成"  
✅ 下载文件数 > 0  
✅ `./downloads/` 文件夹有文件

## 🚫 常见错误

```
❌ ModuleNotFoundError: No module named 'msal'
→ 解决: pip install msal

❌ AADSTS700016: Application ... was not found
→ 解决: Client ID 可能不正确，检查 .env

❌ HTTP 403 Forbidden
→ 解决: 您没有权限访问该资源

❌ ConnectionError
→ 解决: 检查网络连接和防火墙
```

## 🔗 重要链接

| 资源 | 位置 |
|------|------|
| 快速开始 | `MFA_QUICK_START.md` ⭐ |
| 详细指南 | `INTERACTIVE_AUTH_GUIDE.md` |
| 流程图 | `UI_FLOW_VISUALIZATION.md` |
| 日志文件 | `./logs/downloader.log` |
| 下载文件 | `./downloads/` |
| 配置 | `.env` |

## 💡 提示

- 💡 首次运行需要 MFA，之后自动使用缓存
- 💡 可以指定 `--max-pages` 来控制下载量
- 💡 使用 `--verbose` 查看详细进度
- 💡 脚本会自动跳过已下载的文件
- 💡 所有操作都记录在 `./logs/downloader.log`

## 🎊 你已准备好!

```
✅ MSAL 已安装
✅ 脚本已准备
✅ 文档已齐全
✅ 仅等待您运行

现在就开始吧! 🚀
```

---

**记住**: 首次运行时会打开浏览器，完成 MFA 即可!
python main.py --list-pages                # 列出页面
python main.py --list-files                # 列出文件
python main.py --list-lists                # 列出列表
python main.py --list-sites                # 列出站点
```

### 工具命令
```bash
python verify_setup.py                     # 验证配置
python examples.py                         # 查看示例
```

---

## 🔧 配置步骤

### 步骤 1: 依赖安装
```bash
pip install -r requirements.txt
```

### 步骤 2: 获取 Azure 凭证

**自动方式** (推荐):
```bash
pip install azure-cli
python setup_azure.py
```

**手动方式**: 
访问 Azure Portal → App Registrations → Create

### 步骤 3: 配置 .env
```bash
cp .env.example .env
# 编辑 .env，填入:
# - AZURE_TENANT_ID
# - AZURE_CLIENT_ID
# - AZURE_CLIENT_SECRET
# - SHAREPOINT_SITE_URL
```

### 步骤 4: 验证配置
```bash
python verify_setup.py
```

### 步骤 5: 开始使用
```bash
python main.py --download-all
```

---

## 📍 文件位置

| 文件 | 说明 |
|------|------|
| main.py | 应用主程序 |
| .env | 您的配置（自己创建） |
| downloads/ | 下载文件保存位置 |
| logs/ | 日志文件 |
| src/ | 源代码目录 |

---

## 📚 重要文档

| 文档 | 用途 | 何时阅读 |
|------|------|---------|
| [README.md](README.md) | 完整文档 | 第一次使用 |
| [QUICKSTART.md](QUICKSTART.md) | 快速开始 | 没时间时 |
| [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md) | 无法访问Portal | 现在！ |
| [AZURE_SETUP_ALTERNATIVES.md](AZURE_SETUP_ALTERNATIVES.md) | 6种配置方法 | 需要选择时 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 技术架构 | 想深入了解 |
| [examples.py](examples.py) | 代码示例 | 学习编程 |

---

## 🆘 故障排除

### 无法安装 Azure CLI
```bash
# 方法1: Python pip
pip install azure-cli

# 方法2: Windows 包管理器
winget install Microsoft.AzureCLI

# 方法3: 下载MSI
# https://aka.ms/installazurecliwindows
```

### 登录失败
```bash
# 检查网络
ping login.microsoftonline.com

# 使用设备代码流
az login --use-device-code

# 配置代理（如在公司网络）
set HTTP_PROXY=http://proxy:8080
```

### 权限错误
```bash
# 使用管理员账户运行
# 或请IT部门授予权限

# 验证权限
python verify_setup.py
```

### 找不到 SharePoint 站点
```bash
# 检查 URL 格式
# 正确: https://company.sharepoint.com/sites/sitename
# 错误: https://company.sharepoint.com (无 /sites/)

# 确保您有访问权限
```

---

## ⚙️ 常用配置

```env
# .env 文件中最重要的3项

AZURE_TENANT_ID=<从Azure获取>
AZURE_CLIENT_ID=<从Azure获取>
AZURE_CLIENT_SECRET=<从Azure获取>
SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite

# 可选配置
MAX_WORKERS=5                # 并发数
LOG_LEVEL=INFO              # 日志级别
DOWNLOAD_PATH=./downloads   # 保存位置
```

---

## 💡 快速技巧

### 只下载特定内容
```bash
# 仅列出，不下载
python main.py --list-pages

# 然后修改代码或使用 examples.py 自定义
```

### 查看日志
```bash
# 实时查看日志
tail -f logs/sharepoint_downloader.log

# 或在 Windows
Get-Content logs/sharepoint_downloader.log -Wait
```

### 更改下载位置
```env
DOWNLOAD_PATH=D:\MySharePoint  # 编辑这行
```

### 加快下载速度
```env
MAX_WORKERS=10  # 增加并发数（默认5）
```

---

## 🔐 安全检查表

- [ ] .env 文件添加到 .gitignore
- [ ] Client Secret 不要分享
- [ ] 定期更换 Client Secret
- [ ] 权限设置为最小化
- [ ] 审查应用权限每月一次

---

## 📞 获取帮助

1. **快速问题** → 查看本文档
2. **配置问题** → 运行 `python verify_setup.py`
3. **Access Portal失败** → 看 [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md)
4. **其他替代方案** → 看 [AZURE_SETUP_ALTERNATIVES.md](AZURE_SETUP_ALTERNATIVES.md)
5. **官方支持** → https://azure.microsoft.com/support/

---

## ✅ 成功检查列表

- [ ] Azure CLI 已安装
- [ ] 成功运行 setup_azure.py
- [ ] .env 文件已创建并配置
- [ ] verify_setup.py 检查通过
- [ ] 能列出 SharePoint 内容 (`--list-pages`)
- [ ] 能下载文件 (`--download-all`)

全部通过？🎉 恭喜！您已准备就绪！

---

**打印此卡片或收藏此链接以供日后参考！**

更新于: 2024年1月17日
