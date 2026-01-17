# 无法访问Azure Portal - 解决方案总结

亲，我已经为您准备了**多个替代方案**！即使无法访问Azure Portal，您仍然可以完成配置。

## 📚 可用资源

### 1. **快速解决方案** → [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md)
   - ⏱️ 3步骤快速配置
   - 🤖 自动化脚本: `python setup_azure.py`
   - ✅ 最推荐的方案

### 2. **详细替代方案** → [AZURE_SETUP_ALTERNATIVES.md](AZURE_SETUP_ALTERNATIVES.md)
   - 6种不同的配置方法
   - Azure CLI、PowerShell、Graph Explorer等
   - 处理各种场景

### 3. **自动化配置脚本** → `setup_azure.py`
   ```bash
   python setup_azure.py
   ```
   - 完全自动化
   - 无需任何手动配置

---

## 🎯 推荐流程（按优先级）

### 方案 1: 使用自动化脚本 ⭐⭐⭐ (推荐)

```bash
# 1. 安装Azure CLI
pip install azure-cli

# 2. 运行脚本
python setup_azure.py

# 3. 编辑.env文件，添加SharePoint URL
# SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite
```

**优点:**
- 完全自动化
- 无需访问Azure Portal
- 只需浏览器登录一次
- 自动处理所有权限

**所需时间:** 2-3 分钟

---

### 方案 2: 使用 Azure CLI 手动步骤 ⭐⭐⭐

如果自动脚本不行，手动运行命令：

```powershell
# 1. 安装
pip install azure-cli

# 2. 登录
az login

# 3. 创建应用
$app = az ad app create --display-name "SharePoint Downloader" | ConvertFrom-Json
$clientId = $app.appId

# 4. 创建密钥
$secret = az ad app credential reset --id $clientId --display-name "downloader-secret" | ConvertFrom-Json

# 5. 获取租户ID
$tenant = (az account show | ConvertFrom-Json).tenantId

# 6. 添加权限
az ad app permission add --id $clientId --api 00000003-0000-0000-c000-000000000000 `
  --api-permissions 9a5d68fd-e5b5-4257-a627-c25ef8910ed8=Role

# 7. 授予同意
az ad app permission admin-consent --id $clientId

# 打印凭证
Write-Host "Tenant ID: $tenant"
Write-Host "Client ID: $clientId"
Write-Host "Client Secret: $($secret.password)"
```

**所需时间:** 5 分钟

---

### 方案 3: 从 IT 部门获取凭证 ⭐⭐

如果您的公司已有应用：

```
向IT部门请求：
  1. Tenant ID (目录ID)
  2. Client ID (应用ID)
  3. Client Secret (应用密钥)
  
所需权限：
  - Sites.Read.All
  - Files.Read.All  
  - List.Read.All
```

**所需时间:** 根据IT响应时间

---

### 方案 4: 使用 Microsoft Graph Explorer (仅限测试)

如果只想快速测试：
```
访问: https://developer.microsoft.com/graph/graph-explorer
使用您的工作账户登录
测试API调用
```

**所需时间:** 5 分钟
**限制:** 仅用于测试，不适合生产

---

## ⚠️ 常见问题解答

### Q: 我在公司网络，有代理怎么办？

**A:** 配置代理并运行脚本：
```powershell
$env:HTTP_PROXY = "http://proxy.company.com:8080"
$env:HTTPS_PROXY = "http://proxy.company.com:8080"
python setup_azure.py
```

### Q: Azure CLI 无法安装怎么办？

**A:** 尝试替代方法：
```bash
# 方法1: 使用PowerShell (Windows)
Install-Module Microsoft.Graph

# 方法2: 使用Python MSAL
pip install msal

# 方法3: 请IT部门创建应用
```

### Q: 看到"需要管理员权限"错误怎么办？

**A:** 两个解决方案：
1. 使用管理员账户运行脚本
2. 请您的Azure管理员授予权限

### Q: 脚本卡住了怎么办？

**A:** 
```bash
# 按 Ctrl+C 取消
# 然后检查网络连接
ping login.microsoftonline.com

# 重试脚本
python setup_azure.py
```

---

## 🔐 安全提示

⚠️ **重要事项：**

1. **Client Secret 很敏感**
   - 不要提交到Git
   - 不要分享给他人
   - 定期更换
   - 泄露后立即生成新的

2. **.env 文件保护**
   ```bash
   # 在 .gitignore 中确保已添加
   echo ".env" >> .gitignore
   ```

3. **权限最小化**
   - 仅授予必要权限
   - 定期审查权限

---

## 📝 下一步

1. **选择一个方案并执行**

2. **验证配置**
   ```bash
   python verify_setup.py
   ```

3. **测试下载**
   ```bash
   python main.py --list-pages
   ```

4. **开始下载**
   ```bash
   python main.py --download-all
   ```

---

## 📞 需要更多帮助？

| 问题 | 文件 | 说明 |
|------|------|------|
| 无法访问Portal | [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md) | 快速解决方案 |
| 6种配置方法 | [AZURE_SETUP_ALTERNATIVES.md](AZURE_SETUP_ALTERNATIVES.md) | 详细替代方案 |
| 配置验证 | `python verify_setup.py` | 自动检查配置 |
| 代码示例 | [examples.py](examples.py) | 学习使用方法 |
| 完整文档 | [README.md](README.md) | 所有功能说明 |

---

## 🎯 成功标志

当您看到以下信息，说明配置成功：

```
✓ Python版本: 3.7+
✓ 依赖安装: requests, python-dotenv
✓ .env 文件存在
✓ 成功获取访问令牌
✓ SharePoint站点可访问
```

然后运行：
```bash
python main.py --download-all
```

享受您的SharePoint内容下载！🎉

---

**记住:**
- 即使无法访问Azure Portal，**您仍然可以配置应用**
- 自动脚本使一切都变得简单
- 如果有问题，查看 [NO_AZURE_PORTAL_ACCESS.md](NO_AZURE_PORTAL_ACCESS.md)

祝您成功！💪
