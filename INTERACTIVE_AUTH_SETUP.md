# 个人用户认证设置 - 完成总结

## ✅ 已为您设置个人用户认证模式

现在应用支持两种认证方式：

---

## 🔄 两种认证模式对比

| 功能 | 个人认证 | 应用认证 |
|------|---------|---------|
| **命令** | `python main.py --interactive ...` | `python main.py ...` |
| **显示为** | 您的个人名字 | 应用名称 "SharePoint Downloader" |
| **需要** | Tenant ID + Client ID | Tenant ID + Client ID + Secret |
| **管理员看到** | 您个人的访问 | 应用的访问 |
| **适合** | 一次性/手动运行 | 自动化/定时任务 |

---

## 🚀 立即开始使用

### 步骤 1: 安装 MSAL 库

```bash
pip install -r requirements.txt
```

这会安装必需的 MSAL 库用于交互式登录。

### 步骤 2: 获取 Tenant ID 和 Client ID

**方法 A: 自动获取 (推荐)**
```bash
pip install azure-cli
python setup_azure.py
```

**方法 B: 手动获取**
1. 访问 https://portal.azure.com
2. App registrations → New registration
3. 名字: "SharePoint Downloader"
4. Redirect URI: `http://localhost:8400` (重要！)
5. Register
6. 复制 "Application (client) ID" → CLIENT_ID
7. 添加 API permissions → Microsoft Graph
8. 授予权限: Sites.Read.All, Files.Read.All, List.Read.All
9. 获取 Tenant ID (在账户设置或 Portal 中)

### 步骤 3: 配置 .env 文件

编辑 `.env` 文件：

```env
# 必须填入
AZURE_TENANT_ID=您的租户ID
AZURE_CLIENT_ID=您的应用ID
# 个人认证可以留空
AZURE_CLIENT_SECRET=

# 您的 SharePoint URL
SHAREPOINT_SITE_URL=http://intranet.schk.swirecocacola.com/product-library/

# 其他配置
DOWNLOAD_PATH=./downloads
LOG_LEVEL=INFO
```

### 步骤 4: 测试连接

```bash
python main.py --interactive --list-pages
```

**会发生什么：**
1. 浏览器打开登录页面
2. 使用您的工作账户登录
3. 完成双因素认证（如果需要）
4. 授予权限
5. 应用显示您的 SharePoint 页面

### 步骤 5: 开始下载

```bash
python main.py --interactive --download-all
```

---

## 📋 常用命令

```bash
# 列出页面
python main.py --interactive --list-pages

# 列出文件
python main.py --interactive --list-files

# 列出列表
python main.py --interactive --list-lists

# 下载所有内容
python main.py --interactive --download-all

# 仅下载文档
python main.py --interactive --download-documents

# 仅下载页面
python main.py --interactive --download-pages

# 仅下载附件
python main.py --interactive --download-attachments

# 清除缓存的登录信息（用不同账户）
python main.py --logout

# 快速启动向导
python interactive_setup.py
```

---

## 🔐 关于隐私 & 审计

### ✅ 您看到的
- 访问记录显示为您个人的名字
- SharePoint 管理员在审计日志中看到: "[您的名字] 访问了 SharePoint"

### ✅ 您的密码
- **从不**保存到.env或应用
- **只在**登录时输入一次
- **永不**存储或传输给应用

### ✅ 令牌缓存
- 访问令牌被缓存以避免每次都重新登录
- 令牌有有限的有效期（约1小时）
- 可以随时清除: `python main.py --logout`

---

## 🆘 遇到问题？

### 问题: "浏览器没有打开"
**解决:**
```
复制显示的URL，手动粘贴到浏览器
例如: https://microsoft.com/devicelogin
然后输入显示的代码
```

### 问题: "权限不足"
**解决:**
```
在 Azure Portal 中：
1. App registrations → 您的应用
2. API permissions → Add permission
3. Microsoft Graph → Application permissions
4. 添加: Sites.Read.All, Files.Read.All, List.Read.All
5. 点击 "Grant admin consent"
```

### 问题: "每次都要重新登录"
**检查:**
1. 应用是否有写入权限
2. `.tokenCache.json` 文件是否存在
3. 尝试在不同目录运行

### 问题: "无法找到应用"
**确保:**
1. Tenant ID 正确
2. Client ID 正确
3. 应用在同一个租户中创建

---

## 📚 更多资源

| 文档 | 说明 |
|------|------|
| [PERSONAL_AUTH_GUIDE.md](PERSONAL_AUTH_GUIDE.md) | 详细的个人认证指南 |
| [README.md](README.md) | 完整的应用文档 |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 快速命令参考 |
| [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md) | 无法访问Portal时 |

---

## ✨ 特点总结

✅ **无需应用密钥** - 不需要存储敏感的 Client Secret  
✅ **个人身份** - 显示为您个人的访问  
✅ **浏览器登录** - 熟悉的 Microsoft 登录流程  
✅ **自动缓存** - 第一次登录后无需重复输入  
✅ **管理员友好** - 清晰的审计日志  

---

## 🎯 后续步骤

1. **验证您的 .env 配置**
   ```bash
   python verify_setup.py
   ```

2. **列出您的 SharePoint 内容**
   ```bash
   python main.py --interactive --list-pages
   ```

3. **开始下载**
   ```bash
   python main.py --interactive --download-all
   ```

---

**准备好了？** 

运行此命令开始：

```bash
python interactive_setup.py
```

这会引导您完成整个过程！

---

**有任何问题？**

查看 [PERSONAL_AUTH_GUIDE.md](PERSONAL_AUTH_GUIDE.md) 了解完整详情。
