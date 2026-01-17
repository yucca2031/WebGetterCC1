# 个人用户认证指南 - SharePoint 下载器

您已选择使用**个人用户认证**方式。这意味着访问会显示为您个人的操作，而不是一个应用。

## 🎯 工作原理

```
您运行: python main.py --interactive --download-all
   ↓
浏览器打开 Microsoft 登录页面
   ↓
您使用自己的工作账户登录
   ↓
应用获得权限访问 SharePoint
   ↓
审计日志显示: "[您的名字] 访问了 SharePoint"
   ✓ 而不是显示为 "应用XXX 访问了 SharePoint"
```

---

## 🚀 使用步骤

### 第一次运行 (需要登录)

```bash
# 安装依赖
pip install -r requirements.txt

# 使用交互式认证运行
python main.py --interactive --download-all
```

**会发生什么：**
1. 浏览器自动打开 Microsoft 登录页面
2. 输入您的工作账户用户名
3. 输入您的工作账户密码
4. 可能需要完成双因素认证 (如果您的公司启用了)
5. 点击 "Accept" 授予应用权限
6. 应用开始下载文件

### 后续运行 (使用缓存的登录)

```bash
python main.py --interactive --download-all
```

**会发生什么：**
1. 应用检查是否有缓存的登录信息
2. 如果有有效的令牌，直接使用 (不需要重新登录)
3. 如果令牌过期，自动刷新
4. 立即开始下载

### 如果需要用不同账户登录

```bash
# 清除缓存的登录信息
python main.py --logout

# 然后再运行，会提示重新登录
python main.py --interactive --download-all
```

---

## 📝 .env 配置

对于个人用户认证，您的 `.env` 文件应该是这样的：

```env
# 必填
AZURE_TENANT_ID=your-tenant-id

# 必填
AZURE_CLIENT_ID=your-client-id

# 个人认证时可以为空或不填
AZURE_CLIENT_SECRET=

# SharePoint URL
SHAREPOINT_SITE_URL=http://intranet.schk.swirecocacola.com/product-library/

# 其他配置保持不变
DOWNLOAD_PATH=./downloads
MAX_WORKERS=5
LOG_LEVEL=INFO
```

---

## ❓ 如何获取 Tenant ID 和 Client ID？

### 方式 1: 自动获取 (推荐)

```bash
# 需要 Azure CLI
pip install azure-cli

# 运行自动化脚本
python setup_azure.py

# 它会创建应用并给您 Tenant ID 和 Client ID
```

### 方式 2: 手动创建

1. 访问 [Azure Portal](https://portal.azure.com)
2. 搜索 "App registrations"
3. 点击 "New registration"
4. 输入名字: "SharePoint Downloader"
5. 在 "Redirect URI" 中输入: `http://localhost:8400`
   - (这是MSAL库使用的默认本地端口)
6. 点击 "Register"
7. 复制 "Application (client) ID" → 这是 CLIENT_ID
8. 在左侧菜单找 "API permissions"
9. 添加 Microsoft Graph 权限:
   - Sites.Read.All
   - Files.Read.All
   - List.Read.All
10. 点击 "Grant admin consent"

然后从账户信息获取 Tenant ID:
```powershell
az account show
# 或在 Azure Portal 中：Settings → Directories + subscriptions → 您的 Tenant ID
```

---

## 🔐 安全信息

### ✅ 安全的做法:
- ✓ 您的工作账户密码**从不**存储在.env或应用中
- ✓ 只有访问令牌被缓存 (可以随时过期或被撤销)
- ✓ 审计日志显示是您个人的访问
- ✓ 您可以随时清除缓存 (`python main.py --logout`)

### 🚨 注意事项:
- ⚠️ 不要在 `.env` 文件中输入您的密码
- ⚠️ 不要在 `.env` 文件中使用其他人的账户
- ⚠️ `.env` 文件仍然应该在 `.gitignore` 中

---

## 🆘 常见问题

### Q: 浏览器没有打开怎么办?

**A:** 复制显示的URL手动粘贴到浏览器地址栏：
```
请访问此URL进行身份验证:
https://microsoft.com/devicelogin

输入此代码: ABC1234DEFG
```

### Q: 出现"permissions missing"错误

**A:** 需要在Azure门户给应用添加权限：
1. Azure Portal → App registrations → 您的应用
2. API permissions → 添加权限
3. Microsoft Graph → 应用权限
4. 搜索并添加:
   - Sites.Read.All
   - Files.Read.All
   - List.Read.All
5. 点击 "Grant admin consent"

### Q: 每次都要重新登录怎么办?

**A:** 这通常表示缓存没有保存。检查:
1. 应用是否有写入权限到当前目录
2. 尝试在没有限制的目录中运行
3. 检查 `.tokenCache.json` 文件是否存在

### Q: 登录超时怎么办?

**A:** 令牌默认有效期约为1小时。应用会自动刷新。如果超时：
```bash
# 清除缓存并重新登录
python main.py --logout
python main.py --interactive --list-pages
```

### Q: 可以在脚本中自动登录吗?

**A:** 否，个人用户认证**必须**使用交互式登录（您必须手动输入凭证）。如果您需要完全自动化，请使用应用级别认证：
```bash
python main.py --download-all  # (不使用 --interactive)
```

---

## 📋 命令参考

```bash
# 下载所有内容（个人认证）
python main.py --interactive --download-all

# 下载文档（个人认证）
python main.py --interactive --download-documents

# 列出页面（个人认证）
python main.py --interactive --list-pages

# 列出文件（个人认证）
python main.py --interactive --list-files

# 清除登录信息
python main.py --logout

# 使用应用级别认证（不使用 --interactive）
python main.py --download-all
```

---

## ✅ 成功标志

当您看到这样的输出，说明配置成功：

```
ℹ️ 在浏览器中打开登录窗口...
请在浏览器中使用您的工作账户登录

[浏览器打开了]

✓ 用户认证成功，已获取访问令牌
📧 已登录账户: your.name@company.com

✓ 获取站点ID: site-id-xxx
✓ 获取 Drive ID: drive-id-xxx

开始下载...
```

---

## 🎯 总结

| 方面 | 个人认证 | 应用认证 |
|------|---------|---------|
| **何时显示为访问** | 您个人的名字 | "应用XXX" |
| **需要什么** | Tenant ID + Client ID | Tenant ID + Client ID + Secret |
| **需要密码吗** | 是的 (一次) | 不需要 |
| **管理员会看到** | 您个人的访问 | 应用的访问 |
| **自动化脚本** | ❌ 不行 | ✅ 可以 |
| **推荐用于** | 一次性下载/手动运行 | 定时任务/完全自动化 |

---

**准备好了吗？** 运行：

```bash
pip install -r requirements.txt
python main.py --interactive --list-pages
```

看看是否能看到您的SharePoint页面！

---

需要帮助？查看：
- 主 [README.md](README.md) - 完整文档
- [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md) - 无法访问Portal时
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 快速命令参考
