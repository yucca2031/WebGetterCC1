# 如果无法访问Azure Portal - 快速解决方案

## 🚀 最快的解决方案（3步骤）

### 步骤 1: 安装 Azure CLI

**Windows 用户:**
```powershell
# 使用 WinGet (推荐)
winget install Microsoft.AzureCLI

# 或下载 MSI 安装程序
# https://aka.ms/installazurecliwindows

# 或使用 Python
pip install azure-cli
```

**验证安装:**
```bash
az --version
```

### 步骤 2: 运行自动化配置脚本

```bash
python setup_azure.py
```

脚本会：
1. 在您的浏览器中打开Azure登录页面
2. 自动创建应用
3. 生成客户端密钥
4. 配置权限
5. 创建 .env 文件

### 步骤 3: 编辑 .env 文件

打开 `.env` 文件，添加您的 SharePoint 站点URL：

```env
SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite
```

---

## ❓ 无法运行脚本？

### 错误: "az: 找不到命令"

**解决:**
```bash
# 方案1: 添加到PATH（Windows）
setx PATH "%PATH%;C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin"

# 方案2: 使用完整路径
"C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az" login

# 方案3: 重新安装
pip uninstall azure-cli
pip install --upgrade azure-cli
```

### 错误: "无法打开浏览器"

**解决:**
```bash
# 使用设备代码流
az login --use-device-code
# 然后在浏览器中打开显示的URL
```

### 错误: "网络连接失败"

**检查:**
1. 您的网络连接是否正常？
   ```bash
   ping google.com
   ```

2. 是否在公司代理后面？
   ```bash
   # 配置代理
   set HTTP_PROXY=http://proxy.company.com:8080
   set HTTPS_PROXY=http://proxy.company.com:8080
   az login
   ```

3. 防火墙是否阻止了 login.microsoftonline.com？
   - 联系您的IT部门

---

## 📋 获取现有应用凭证

### 如果您的公司已有应用

**询问您的IT部门:**
```
我需要一个用于SharePoint API访问的应用，请提供：
- Tenant ID (目录ID)
- Client ID (应用ID)  
- Client Secret (应用密钥)

所需权限：
- Microsoft Graph API
- Sites.Read.All
- Files.Read.All
- List.Read.All
```

**或者获取您的Tenant ID:**
```powershell
# 如果您有Office 365账户
az login
az account show

# 您会看到 tenantId
```

---

## 🔧 手动方式（如果一切都失败）

### 临时测试配置

如果您只是想快速测试应用：

```bash
# 编辑 .env
AZURE_TENANT_ID=common
AZURE_CLIENT_ID=04b07795-8ddb-461a-bbee-02f9e1bf7b46
AZURE_CLIENT_SECRET=XXXXXXX
SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite
```

> ⚠️ **警告**: 上面的 CLIENT_ID 是Microsoft官方演示应用，仅用于测试！生产环境必须使用自己的应用。

---

## 📞 需要帮助？

1. **检查这个文件**: [AZURE_SETUP_ALTERNATIVES.md](AZURE_SETUP_ALTERNATIVES.md)
   - 有6种配置方法

2. **运行验证脚本**: 
   ```bash
   python verify_setup.py
   ```
   - 会检查所有配置

3. **查看日志**:
   ```bash
   cat logs/sharepoint_downloader.log
   ```
   - 显示详细错误信息

4. **联系Azure支持**:
   - https://azure.microsoft.com/en-us/support/

---

## ✅ 成功标志

当您看到这样的输出，说明配置成功：

```
✓ Python版本: 3.9.0
✓ 已安装: requests
✓ 已安装: python-dotenv
✓ .env 文件存在
✓ 成功获取访问令牌
```

然后您可以运行：
```bash
python main.py --download-all
```

开始下载您的SharePoint内容！

---

**完全无法访问Azure？**

没关系！请：
1. 联系您公司的IT/Azure管理员
2. 请他们为您创建应用并提供凭证
3. 将凭证放入.env文件
4. 完成！
