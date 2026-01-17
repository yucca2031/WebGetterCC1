# SharePoint 下载器 - 快速开始指南

## 5分钟快速开始

### 1. 安装依赖（1分钟）

```bash
pip install -r requirements.txt
```

### 2. Azure AD 应用注册（2分钟）

**方案 A: 自动配置（推荐）**

如果无法访问 Azure Portal，使用自动化脚本：

```bash
# 安装 Azure CLI
pip install azure-cli

# 运行自动化配置脚本（会在浏览器中打开登录页面）
python setup_azure.py
```

脚本会自动完成所有配置，包括：
- 登录到Azure
- 创建应用注册
- 生成客户端密钥
- 配置API权限
- 创建.env文件

**方案 B: 手动配置**

访问 [Azure Portal](https://portal.azure.com) 并按照以下步骤：

```
App Registration → New Registration
  ↓
Name: "SharePoint Downloader"
  ↓
Register
  ↓
Copy: Application (client) ID
     Directory (tenant) ID
     Create Client Secret → Copy Secret Value
  ↓
API Permissions → Add Permission
  ↓
Microsoft Graph → Application Permissions
  ↓
Search and add:
  - Sites.Read.All
  - Files.Read.All
  - List.Read.All
  ↓
Grant Admin Consent
```

### 3. 配置环境（2分钟）

复制示例配置文件：
```bash
cp .env.example .env
```

编辑 `.env` 填入从Azure复制的信息：

```env
AZURE_TENANT_ID=<从Azure复制的租户ID>
AZURE_CLIENT_ID=<从Azure复制的应用ID>
AZURE_CLIENT_SECRET=<从Azure复制的客户端密钥>
SHAREPOINT_SITE_URL=<您的SharePoint站点URL>
```

获取SharePoint站点URL：
- 打开您的SharePoint站点
- 从地址栏复制URL（通常格式为 `https://company.sharepoint.com/sites/sitename`）

### 4. 开始下载

```bash
# 下载所有内容
python main.py --download-all

# 或只下载特定内容
python main.py --download-documents
python main.py --download-pages
python main.py --download-attachments
```

## 文件下载到哪里？

默认下载到：`./downloads/`

您可以在 `.env` 中修改 `DOWNLOAD_PATH` 来改变位置。

## 查看日志

```
logs/sharepoint_downloader.log
```

## 常见问题

**Q: 显示权限错误？**
A: 检查是否已在Azure门户点击 "Grant Admin Consent"，权限可能需要几分钟才能生效。

**Q: 无法找到站点？**
A: 验证 `SHAREPOINT_SITE_URL` 是否正确且您有访问权限。

**Q: 下载速度慢？**
A: 在 `.env` 中增加 `MAX_WORKERS` 的值（例如改为 10）。

## 更多信息

查看 [README.md](README.md) 了解完整文档和高级配置。
