# SharePoint 页面和文档附件下载器

一个功能完整的Python应用，用于从Microsoft SharePoint站点下载所有页面、文档和附件。

## 🎯 快速开始

### 对于 SharePoint Online (带 MFA 支持) ⭐⭐⭐ 新功能!

```powershell
# 安装 MSAL 库 (首次)
.venv\Scripts\pip install msal

# 运行交互式下载器 (支持 MFA)
.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200
```

**📖 详细指南**: 查看 [MFA_QUICK_START.md](MFA_QUICK_START.md)

### 对于 On-Premises SharePoint (内网)

```powershell
# 运行 On-Premises 下载器
.venv\Scripts\python.exe downloader_onprem.py --crawl --max-pages 100
```

## 功能特性

✓ **身份认证**
  - 使用Azure AD (OAuth 2.0) 进行安全认证
  - 自动处理访问令牌管理

✓ **内容下载**
  - 下载SharePoint文档库中的所有文档和文件
  - 下载所有页面（保存为HTML格式）
  - 下载列表项的附件
  - 支持递归下载子文件夹

✓ **列表功能**
  - 列出所有SharePoint站点信息
  - 列出所有列表
  - 列出所有页面
  - 列出所有文件和文件夹

✓ **高级特性**
  - 自动重试机制（失败自动重试）
  - 并发下载支持（提高下载速度）
  - 自动创建目录结构
  - 避免重复下载（已存在的文件会被跳过）
  - 详细的日志记录
  - 安全的文件名处理（移除非法字符）

## 系统要求

- Python 3.7+
- Windows / Linux / macOS
- 互联网连接
- Azure AD 应用注册（用于SharePoint访问）

## 安装步骤

### 1. 克隆或下载项目

```bash
cd WebGetterCC1
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置Azure AD应用

#### 步骤 A: 在Azure门户中创建应用注册

1. 访问 [Azure Portal](https://portal.azure.com)
2. 选择 **Azure Active Directory** → **应用注册** → **新建注册**
3. 输入应用名称，例如 "SharePoint Downloader"
4. 选择支持的账户类型（通常选择 "仅限此组织目录中的账户"）
5. 点击 **注册**

#### 步骤 B: 获取应用凭证

1. 在应用概述页面，复制 **应用 (客户端) ID** → 这是 `AZURE_CLIENT_ID`
2. 点击 **证书和机密**
3. 创建新客户端密钥，复制值 → 这是 `AZURE_CLIENT_SECRET`
4. 返回概述页，复制 **目录 (租户) ID** → 这是 `AZURE_TENANT_ID`

#### 步骤 C: 配置API权限

1. 在应用页面，点击 **API 权限**
2. 点击 **添加权限** → **Microsoft Graph**
3. 选择 **应用权限**
4. 搜索并添加以下权限：
   - `Sites.Read.All` - 读取所有站点
   - `Files.Read.All` - 读取所有文件
   - `List.Read.All` - 读取所有列表

5. 点击 **为 [租户名] 授予管理员同意**

### 4. 配置环境变量
#### 选项 A: 自动配置 (推荐)

如果您无法访问Azure Portal，可以使用自动化脚本：

```bash
# 需要安装 Azure CLI
pip install azure-cli

# 运行自动化配置脚本
python setup_azure.py
```

这个脚本会：
- 引导您登录Azure
- 自动创建应用注册
- 生成客户端密钥
- 配置API权限
- 生成.env文件

#### 选项 B: 手动配置
复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入从Azure门户获取的值：

```env
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite
DOWNLOAD_PATH=./downloads
MAX_WORKERS=5
LOG_LEVEL=INFO
```

**配置说明：**

| 参数 | 说明 | 示例 |
|------|------|------|
| `AZURE_TENANT_ID` | Azure AD 租户ID | `12345678-1234-1234-1234-123456789abc` |
| `AZURE_CLIENT_ID` | Azure AD 应用ID | `abcdef00-0000-0000-0000-000000000000` |
| `AZURE_CLIENT_SECRET` | Azure AD 应用密钥 | 从Azure门户复制 |
| `SHAREPOINT_SITE_URL` | SharePoint站点URL | `https://company.sharepoint.com/sites/mysite` |
| `DOWNLOAD_PATH` | 下载文件保存路径 | `./downloads` |
| `MAX_WORKERS` | 并发下载线程数 | `5` |
| `LOG_LEVEL` | 日志级别 | `INFO` 或 `DEBUG` |

## 使用方法

### 基本命令

```bash
# 下载所有内容（文档、页面、附件）
python main.py --download-all

# 仅下载文档
python main.py --download-documents

# 仅下载页面
python main.py --download-pages

# 仅下载附件
python main.py --download-attachments
```

### 列表命令

```bash
# 列出站点信息
python main.py --list-sites

# 列出所有列表
python main.py --list-lists

# 列出所有页面
python main.py --list-pages

# 列出所有文件
python main.py --list-files
```

### 获取帮助

```bash
python main.py --help
```

## 项目结构

```
WebGetterCC1/
├── main.py                 # 主应用程序入口
├── requirements.txt        # Python依赖列表
├── .env.example           # 环境变量示例
├── .env                   # 环境变量（需要手动创建并填写）
├── config/
│   ├── __init__.py
│   └── config.py          # 应用配置
├── src/
│   ├── __init__.py
│   ├── auth.py            # Azure AD 认证模块
│   ├── sharepoint_client.py  # SharePoint API 客户端
│   └── downloader.py      # 文件下载管理器
├── downloads/             # 下载文件保存位置
├── logs/                  # 日志文件位置
└── README.md             # 本说明文档
```

## 文件说明

### [main.py](main.py)
- 应用入口点
- 提供CLI命令行接口
- 集成认证、API调用和下载功能

### [config/config.py](config/config.py)
- 应用配置管理
- 从 `.env` 文件加载环境变量
- 定义API端点、重试策略等参数

### [src/auth.py](src/auth.py)
- Azure AD 认证实现
- 使用客户端凭证流获取访问令牌
- 管理身份验证头

### [src/sharepoint_client.py](src/sharepoint_client.py)
- Microsoft Graph API 客户端
- 获取站点信息、列表、文件、页面等
- 实现API调用和数据解析

### [src/downloader.py](src/downloader.py)
- 文件下载管理器
- 处理文件保存和目录创建
- 支持递归下载和重复检测
- 生成下载统计报告

## 常见问题

### Q: 如何获取SharePoint站点URL？
A: 访问您的SharePoint站点，从浏览器地址栏复制URL。例如：
   `https://company.sharepoint.com/sites/mysite`

### Q: 下载的文件保存在哪里？
A: 默认保存在项目的 `downloads/` 目录下。您可以在 `.env` 文件中修改 `DOWNLOAD_PATH` 来改变保存位置。

### Q: 如何解决权限错误？
A: 
1. 确保在Azure门户中正确配置了API权限
2. 确保已点击 "为 [租户名] 授予管理员同意"
3. 等待几分钟，权限可能需要时间生效

### Q: 可以下载特定的文件夹或列表吗？
A: 当前版本会下载所有内容。如果需要选择性下载，可以修改代码中的 `download_all()` 方法。

### Q: 程序出现错误怎么办？
A: 
1. 检查 `logs/sharepoint_downloader.log` 文件查看详细错误信息
2. 确保所有配置参数正确
3. 检查网络连接
4. 尝试在 `.env` 中设置 `LOG_LEVEL=DEBUG` 获取更详细的日志

## 错误排查

### 认证错误 (401 Unauthorized)
- 检查 `AZURE_CLIENT_ID` 和 `AZURE_CLIENT_SECRET` 是否正确
- 检查租户ID是否正确
- 确保应用权限已授予

### 找不到站点 (404 Not Found)
- 验证 `SHAREPOINT_SITE_URL` 是否正确
- 确保您有权访问该站点

### 下载速度慢
- 增加 `MAX_WORKERS` 的值（在 `.env` 中）
- 检查网络连接速度

### 文件被锁定或权限拒绝
- 确保没有其他程序打开正在下载的文件
- 检查保存目录的权限

## 安全建议

1. **不要提交 `.env` 文件到版本控制系统**
   - `.env` 包含敏感的凭证信息
   - 使用 `.gitignore` 排除它

2. **定期轮换客户端密钥**
   - 在Azure门户定期更新客户端密钥
   - 更新后重新配置 `.env` 文件

3. **限制应用权限**
   - 仅授予必要的权限
   - 定期审查授予的权限

4. **使用代理（可选）**
   - 如果需要通过代理服务器访问，在 `.env` 中配置 `PROXY`

## 高级配置

### 自定义日志

在 `.env` 中修改以下参数：

```env
LOG_LEVEL=DEBUG          # 调试模式（显示更多信息）
LOG_FILE=./logs/app.log  # 自定义日志文件位置
```

### 自定义重试策略

在 `config/config.py` 中修改：

```python
MAX_RETRIES=3      # 最大重试次数
RETRY_DELAY=2      # 重试延迟（秒）
```

### 使用代理

```env
PROXY=http://proxy.company.com:8080
```

## 性能优化

1. **增加下载线程数**
   ```env
   MAX_WORKERS=10  # 默认为5
   ```

2. **调整块大小**
   ```env
   CHUNK_SIZE=2097152  # 2MB（默认1MB）
   ```

## 许可证

MIT License

## 支持

如有问题或建议，请查阅日志文件或联系项目维护者。

## 更新日志

### v1.0.0 (2024-01-17)
- 初始版本发布
- 支持文档、页面、附件下载
- 完整的Azure AD认证
- CLI命令行接口
