# SharePoint Online 交互式认证指南 (支持 MFA)

## 概述

新的 `downloader_interactive.py` 脚本使用 **Azure AD 交互式认证**，支持多因素认证 (MFA)。

## 为什么需要交互式认证?

- ✅ **支持 MFA** - 使用浏览器完成多因素认证
- ✅ **个人身份** - 以您的用户身份登录，而非应用身份
- ✅ **动态令牌** - 自动获取和刷新访问令牌
- ✅ **安全** - 不需要保存密码或密钥

## 快速开始

### 第一步：确保安装了必要的库

```powershell
.venv\Scripts\pip install msal
```

### 第二步：运行脚本 (会自动打开浏览器)

#### 选项 A：递归爬取整个网站

```powershell
.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200
```

这会：
1. 🌐 在浏览器中打开登录窗口
2. 提示您完成 MFA 认证
3. 🕷️ 开始递归爬取网站
4. 💾 自动下载所有找到的文件

#### 选项 B：下载首页的所有文件

```powershell
.venv\Scripts\python.exe downloader_interactive.py --download-all
```

#### 选项 C：只爬取，显示详细信息

```powershell
.venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 50 --verbose
```

## 认证流程解析

### 首次运行

```
1. 脚本启动
   ↓
2. 检查认证缓存 (无缓存)
   ↓
3. 打开浏览器窗口
   ↓
4. 您输入用户名和密码
   ↓
5. 输入 MFA 验证码 (短信/APP)
   ↓
6. 浏览器重定向回脚本
   ↓
7. 脚本获得访问令牌
   ↓
8. 开始下载
```

### 后续运行

```
1. 脚本启动
   ↓
2. 检查认证缓存 (有缓存)
   ↓
3. 使用缓存令牌
   ↓
4. 跳过浏览器登录
   ↓
5. 直接开始下载
```

## 清除认证缓存

如果需要使用不同账户登录：

```powershell
.venv\Scripts\python.exe downloader_interactive.py --clear-cache
```

下次运行时将需要重新登录。

## 命令参数说明

| 参数 | 说明 |
|------|------|
| `--crawl` | 递归爬取网站 |
| `--download-all` | 下载首页的所有文件 |
| `--max-pages 200` | 最多爬取 200 页 (默认 100) |
| `--verbose` | 显示详细日志 |
| `--clear-cache` | 清除认证缓存 |
| `--url <URL>` | 指定 SharePoint URL |

## 常见问题

### Q: MFA 时浏览器没有打开?
A: 检查防火墙设置。MFA 时可能需要手动打开浏览器访问提示的 URL。

### Q: 令牌过期了怎么办?
A: 脚本会自动重新认证。如果问题持续，清除缓存:
```powershell
.venv\Scripts\python.exe downloader_interactive.py --clear-cache
```

### Q: 下载中断了怎么办?
A: 再次运行相同命令，脚本会跳过已下载的文件。

### Q: 如何切换账户?
A: 运行清除缓存命令:
```powershell
.venv\Scripts\python.exe downloader_interactive.py --clear-cache
```
然后重新运行下载命令，系统会提示重新登录。

## 配置文件 (.env)

关键配置项：

```
AZURE_TENANT_ID=6222676d-39b9-4981-a06e-b47d1ad436ec
AZURE_CLIENT_ID=a078c9ef-0e62-43c7-94f1-cb505b1231b5
SHAREPOINT_SITE_URL=https://globalscc.sharepoint.com/sites/scc1
DOWNLOAD_PATH=./downloads
```

## 日志输出

所有操作记录保存到：
- **屏幕**: 实时进度显示
- **文件**: `./logs/downloader.log`

## 认证原理

1. **MSAL (Microsoft Authentication Library)**
   - 与 Azure AD 通信
   - 处理 OAuth 2.0 流程
   - 自动管理令牌缓存

2. **访问令牌**
   - 由 Azure AD 签发
   - 用于访问 SharePoint Online
   - 自动刷新 (内置缓存)

3. **MFA 支持**
   - 通过浏览器完成
   - MSAL 自动处理重定向
   - 支持所有 Azure MFA 方法

## 故障排除

### 错误：MSAL 库未安装
```
运行: .venv\Scripts\pip install msal
```

### 错误：获取令牌失败
1. 检查网络连接
2. 确认租户 ID 和 Client ID 正确
3. 检查防火墙/代理设置

### 错误：403 Forbidden
- 您没有访问该站点的权限
- 联系 SharePoint 管理员申请权限

## 相比之前的方法

| 特性 | On-Premises NTLM | Online OAuth |
|------|------------------|--------------|
| 支持 MFA | ❌ | ✅ |
| 需要保存密码 | ✅ | ❌ |
| 适用于 | 内网 SharePoint | 云端 SharePoint Online |
| 认证方式 | Windows 集成 | Azure AD |
| 需要浏览器 | ❌ | ✅ (初次) |

## 脚本流程图

```
┌─ 启动 downloader_interactive.py
│
├─ 验证 MSAL 库
│
├─ 初始化交互式认证器
│
├─ 打开浏览器 (首次或缓存过期)
│  └─ 用户输入: 用户名 → 密码 → MFA
│
├─ 获取访问令牌
│
├─ 创建 SharePoint Online 客户端
│
├─ 爬取/下载操作
│  ├─ 递归爬取网站 (--crawl)
│  └─ 下载所有文件 (--download-all)
│
└─ 完成，生成报告
```

## 更多帮助

查看日志文件了解详细信息：
```powershell
cat ./logs/downloader.log
```

或使用详细模式：
```powershell
.venv\Scripts\python.exe downloader_interactive.py --crawl --verbose
```
