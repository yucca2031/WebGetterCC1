# Azure Portal 无法访问 - 替代解决方案

如果您无法访问 Azure Portal，本文档提供了多个替代方案。

## 🔍 故障排查 - 首先尝试这些步骤

### 1. 检查网络连接
```powershell
# 测试连接
ping portal.azure.com
# 或使用 curl
curl -I https://portal.azure.com
```

### 2. 尝试其他浏览器
- 清除浏览器缓存和Cookie
- 使用隐私/无痕模式
- 尝试另一个浏览器（Edge, Firefox, Chrome）

### 3. 检查您的Azure账户
```powershell
# 确认您有Microsoft账户或工作账户
# 访问: https://account.microsoft.com
```

### 4. 检查代理/防火墙设置
如果在公司网络：
- 检查是否需要代理服务器
- 确认 portal.azure.com 未被阻止
- 联系您的IT部门

---

## ✅ 方案 1: 使用 Azure CLI (推荐)

如果您可以安装Azure CLI，可以完全通过命令行完成配置。

### 安装 Azure CLI

```powershell
# Windows - 使用 MSI 安装程序
# 从这里下载: https://aka.ms/installazurecliwindows
# 或使用 WinGet
winget install Microsoft.AzureCLI

# 或使用 Python
pip install azure-cli
```

### 创建应用注册 (使用CLI)

```powershell
# 1. 登录到Azure
az login

# 2. 设置变量
$appName = "SharePoint-Downloader"
$displayName = "SharePoint Downloader"

# 3. 创建应用注册
$app = az ad app create --display-name $displayName | ConvertFrom-Json
$appId = $app.appId
$tenantId = (az account show | ConvertFrom-Json).tenantId

Write-Host "Application ID (Client ID): $appId"
Write-Host "Tenant ID: $tenantId"

# 4. 创建客户端密钥
$secret = az ad app credential reset --id $appId --display-name "downloader-secret" | ConvertFrom-Json
$clientSecret = $secret.password

Write-Host "Client Secret: $clientSecret"

# 5. 添加API权限 (Graph API)
az ad app permission add --id $appId --api 00000003-0000-0000-c000-000000000000 `
  --api-permissions 9a5d68fd-e5b5-4257-a627-c25ef8910ed8=Role `
                     e1fe6dd8-ba31-4d61-89e7-88639da4683d=Role `
                     37f7f235-527c-4136-accd-4a02d197296e=Role

# 6. 授予管理员同意
$appId | ForEach-Object {
  az ad app permission admin-consent --id $_
}

Write-Host "应用配置完成！"
Write-Host "Tenant ID: $tenantId"
Write-Host "Client ID: $appId"
Write-Host "Client Secret: $clientSecret"
```

---

## ✅ 方案 2: 使用 PowerShell (Microsoft Graph Module)

### 安装模块

```powershell
# 安装Microsoft Graph PowerShell SDK
Install-Module Microsoft.Graph -Scope CurrentUser

# 连接到Microsoft Graph
Connect-MgGraph -Scopes "Application.ReadWrite.All", "AppRoleAssignment.ReadWrite.All"
```

### 创建应用

```powershell
# 导入模块
Import-Module Microsoft.Graph.Applications

# 创建应用
$params = @{
    displayName = "SharePoint Downloader"
    requiredResourceAccess = @(
        @{
            resourceAppId = "00000003-0000-0000-c000-000000000000"  # Microsoft Graph
            resourceAccess = @(
                @{
                    id = "9a5d68fd-e5b5-4257-a627-c25ef8910ed8"    # Sites.Read.All
                    type = "Role"
                },
                @{
                    id = "e1fe6dd8-ba31-4d61-89e7-88639da4683d"    # Files.Read.All
                    type = "Role"
                },
                @{
                    id = "37f7f235-527c-4136-accd-4a02d197296e"    # List.Read.All
                    type = "Role"
                }
            )
        }
    )
}

$app = New-MgApplication @params

Write-Host "Application ID: $($app.AppId)"
Write-Host "Application Object ID: $($app.Id)"

# 创建密钥
$credentialParams = @{
    applicationId = $app.Id
    passwordCredential = @{
        displayName = "downloader-secret"
        endDateTime = (Get-Date).AddYears(1)
    }
}

$credential = Add-MgApplicationPassword @credentialParams

Write-Host "Client Secret: $($credential.SecretText)"
```

---

## ✅ 方案 3: 使用现有的应用凭证

如果您的公司IT部门已经创建了应用，他们可能已经为您配置好：

### 从公司IT获取

1. **联系您的IT部门/管理员**
   - 告诉他们您需要一个用于SharePoint访问的应用
   - 请求以下信息：
     - Tenant ID
     - Client ID (Application ID)
     - Client Secret

2. **或者，如果已有Teams/Office 365凭证**
   ```powershell
   # 获取Tenant ID
   az login
   az account show
   ```

---

## ✅ 方案 4: 使用 Microsoft Graph Explorer

如果只是想测试API访问：

1. 访问: https://developer.microsoft.com/en-us/graph/graph-explorer
2. 使用您的工作账户登录
3. 测试API调用
4. 这不需要创建应用注册

---

## ✅ 方案 5: 使用委派流程 (用户交互认证)

不需要Client Secret，用户每次登录时交互认证：

```python
from msal import PublicClientApplication
import webbrowser

# 配置（仅需要Client ID）
CLIENT_ID = "your-client-id"
TENANT_ID = "your-tenant-id"

app = PublicClientApplication(
    CLIENT_ID,
    authority=f"https://login.microsoftonline.com/{TENANT_ID}"
)

# 获取令牌
result = app.acquire_token_interactive(
    scopes=["https://graph.microsoft.com/.default"]
)

if "access_token" in result:
    print(f"成功获取令牌：{result['access_token'][:20]}...")
else:
    print(f"错误：{result.get('error')}")
```

---

## ✅ 方案 6: 临时测试凭证

如果您只想测试应用功能：

```bash
# 使用演示凭证（仅用于测试）
# 创建 .env 文件

AZURE_TENANT_ID=common
AZURE_CLIENT_ID=04b07795-8ddb-461a-bbee-02f9e1bf7b46  # Microsoft Azure CLI demo app
# 注意：这是Microsoft官方的演示应用，不应该用于生产环境
```

---

## 📞 联系Microsoft支持

如果上述方案都不奏效：

### 官方支持
- **Azure Support**: https://azure.microsoft.com/en-us/support/
- **Microsoft 365 Support**: https://admin.microsoft.com/
- **Community Forum**: https://aka.ms/AzureCommunity

### 常见问题代码
- **403 Forbidden** - 需要管理员权限
- **401 Unauthorized** - 认证失败
- **503 Service Unavailable** - Azure服务暂时不可用

---

## 🔧 快速检查清单

- [ ] 网络连接正常 (能访问其他网站)
- [ ] 使用正确的Microsoft账户登录
- [ ] 在浏览器的隐私模式下尝试
- [ ] 清除浏览器缓存和Cookie
- [ ] 尝试不同的浏览器
- [ ] 检查是否在公司代理后面
- [ ] 确认账户有Azure权限

---

## 🎯 推荐方案排序

1. **如果可以在命令行工作** → 使用方案 1 (Azure CLI)
2. **如果您是管理员** → 使用方案 2 (PowerShell)
3. **如果只想快速测试** → 使用方案 4 (Graph Explorer)
4. **如果公司已配置** → 使用方案 3 (获取现有凭证)
5. **如果都不行** → 方案 6 (临时测试) 或联系支持

---

## 📝 关键信息

获取以下3个信息即可使用应用：

```env
AZURE_TENANT_ID=<从上述任何方案获取>
AZURE_CLIENT_ID=<从上述任何方案获取>
AZURE_CLIENT_SECRET=<从上述任何方案获取>
```

完成后，按照主 [README.md](README.md) 继续配置。

---

**最后更新**: 2024年1月17日
**适用于**: SharePoint Downloader v1.0.0+
