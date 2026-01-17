# 🖼️ 用户界面和流程可视化

## 📱 登录流程图

```
┌─────────────────────────────────────────────────────┐
│         运行 downloader_interactive.py              │
└────────────────┬──────────────────────────────────┘
                 │
                 ↓
      ┌──────────────────────┐
      │ 检查认证缓存存在?    │
      └──────┬───────────┬──┘
             │ 是        │ 否
             ↓           ↓
        ┌────────┐  ┌──────────────────┐
        │ 使用   │  │ 打开浏览器       │
        │ 缓存   │  │ 进行登录         │
        │ 令牌   │  └────────┬─────────┘
        └────┬───┘           │
             │               ↓
             │        ┌──────────────────┐
             │        │ 微软登录页面     │
             │        │ 输入: 用户名/密码│
             │        └────────┬─────────┘
             │                 │
             │                 ↓
             │        ┌──────────────────┐
             │        │ MFA 验证         │
             │        │ 输入: 验证码     │
             │        └────────┬─────────┘
             │                 │
             └────────┬────────┘
                      ↓
             ┌──────────────────┐
             │ 获得访问令牌     │
             └────────┬─────────┘
                      ↓
             ┌──────────────────┐
             │ 连接 SharePoint  │
             └────────┬─────────┘
                      ↓
        ┌─────────────┴──────────────┐
        │ 爬取还是下载?             │
        └─────────────┬──────────────┘
                  ┌───┴────┐
                  ↓        ↓
         ┌──────────────┐ ┌──────────────┐
         │ --crawl      │ │ --download   │
         │ 递归爬取网站 │ │ 只下载首页   │
         └──────┬───────┘ └──────┬───────┘
                │                │
                └────────┬───────┘
                         ↓
          ┌──────────────────────────┐
          │ 下载文件到 ./downloads/  │
          └──────────┬───────────────┘
                     ↓
          ┌──────────────────────────┐
          │ ✅ 完成!                 │
          │ 📊 显示统计信息          │
          └──────────────────────────┘
```

## 🖥️ 终端输出示例

### 首次运行 (带 MFA)

```
PS E:\...\WebGetterCC1> .venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 100

============================================================
SharePoint Online 交互式下载器 (支持 MFA)
============================================================

📋 步骤 1: 初始化认证...
✓ 认证器已初始化

🔐 步骤 2: 获取访问令牌...
📲 请注意: 浏览器将打开，请在浏览器中完成登录
⚠️ 如果需要 MFA，请按照提示完成多因素认证

[此时浏览器自动打开，显示微软登录页面]

用户操作序列:
1. 输入: ychan@company.com
2. 输入: 密码
3. 选择验证方式 (手机/邮箱)
4. 输入: 验证码
5. 浏览器自动关闭

[几秒后...]

✓ 成功获得访问令牌
📧 已登录账户: ychan@company.com

📡 步骤 3: 连接 SharePoint Online...
✓ 已连接: https://globalscc.sharepoint.com/sites/scc1

🕷️ 步骤 4: 开始递归爬取 (最多 100 页)...
[1/100] 正在访问: https://globalscc.sharepoint.com/sites/scc1
  📄 发现 45 个文档
  🔗 发现 12 个页面链接
  ✓ 成功
[2/100] 正在访问: https://globalscc.sharepoint.com/sites/scc1/Pages/Documents
  📄 发现 23 个文档
  🔗 发现 8 个页面链接
  ✓ 成功
[3/100] 正在访问: https://globalscc.sharepoint.com/sites/scc1/Pages/Policies
  📄 发现 67 个文档
  🔗 发现 5 个页面链接
  ✓ 成功
...
[爬取进行中...]
...

============================================================
🕷️ 爬取完成!
============================================================
页面已访问: 28
页面失败: 0
文件已发现: 324

💾 步骤 5: 下载所有找到的文件...
[1/324] 下载: Document_001.pdf
  ✓ 下载成功: Document_001.pdf
[2/324] 下载: Spreadsheet_002.xlsx
  ✓ 下载成功: Spreadsheet_002.xlsx
[3/324] 下载: Report_003.docx
  ✓ 下载成功: Report_003.docx
...
[下载进行中...]
...

============================================================
📦 下载完成!
============================================================
✓ 成功: 324
✗ 失败: 0
💾 保存位置: E:\Development\Experiment_Project\WebGetterCC1\downloads

============================================================
✅ 完成
============================================================
```

### 后续运行 (使用缓存，无需 MFA)

```
PS E:\...\WebGetterCC1> .venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 100

============================================================
SharePoint Online 交互式下载器 (支持 MFA)
============================================================

📋 步骤 1: 初始化认证...
✓ 认证器已初始化

🔐 步骤 2: 获取访问令牌...
ℹ️ 从缓存中找到现有账户，使用缓存的令牌...
✓ 从缓存中成功获取访问令牌
📧 已登录账户: ychan@company.com

[无需打开浏览器，继续进行...]

📡 步骤 3: 连接 SharePoint Online...
✓ 已连接: https://globalscc.sharepoint.com/sites/scc1

🕷️ 步骤 4: 开始递归爬取 (最多 100 页)...

[爬取和下载继续...]
```

## 🌐 浏览器界面

### 登录页面
```
╔════════════════════════════════════════════════╗
║                                                ║
║  Microsoft                                     ║
║                                                ║
║  Sign in to your account                       ║
║                                                ║
║  ┌────────────────────────────────────────┐   ║
║  │ Email or phone                         │   ║
║  │                                        │   ║
║  │ ychan@company.com                      │   ║
║  └────────────────────────────────────────┘   ║
║                                                ║
║              [ Sign in ]                       ║
║                                                ║
║  ─────────────────────────────────────────    ║
║  Don't have an account? Create one            ║
║                                                ║
╚════════════════════════════════════════════════╝

         ↓ [用户输入密码]

╔════════════════════════════════════════════════╗
║                                                ║
║  Sign in to your account                       ║
║                                                ║
║  ┌────────────────────────────────────────┐   ║
║  │ Password                               │   ║
║  │                                        │   ║
║  │ ••••••••                               │   ║
║  └────────────────────────────────────────┘   ║
║                                                ║
║    ☐ Keep me signed in                        ║
║                                                ║
║              [ Sign in ]                       ║
║                                                ║
╚════════════════════════════════════════════════╝

         ↓ [验证 MFA]

╔════════════════════════════════════════════════╗
║                                                ║
║  Verify your identity                          ║
║                                                ║
║  More information is required to keep your     ║
║  account secure.                               ║
║                                                ║
║  ☐ Approve a request on my Microsoft          ║
║    Authenticator app                          ║
║                                                ║
║  ☐ Use a verification code from my            ║
║    Authenticator app                          ║
║                                                ║
║  ● Approve a request on my phone               ║
║    Sending a request to: +86 1234567***       ║
║    Allow                  Deny                 ║
║                                                ║
║  ─────────────────────────────────────────    ║
║  ☐ Text me a verification code                ║
║                                                ║
╚════════════════════════════════════════════════╝

         ↓ [用户在手机上批准请求]

╔════════════════════════════════════════════════╗
║                                                ║
║  Redirecting...                                ║
║                                                ║
║  You have successfully signed in.              ║
║  You will be redirected automatically.         ║
║                                                ║
║  If you are not redirected, click here.        ║
║                                                ║
╚════════════════════════════════════════════════╝

[浏览器自动关闭，脚本获得令牌继续执行]
```

## 📊 下载进度示例

```
💾 步骤 5: 下载所有找到的文件...
[1/324] 下载: 2025-Newsletter-January.pdf
  ✓ 下载成功: 2025-Newsletter-January.pdf
[2/324] 下载: Monthly-Report-Dec.xlsx
  ✓ 下载成功: Monthly-Report-Dec.xlsx
[3/324] 下载: Training-Guide-2024.docx
  ✓ 下载成功: Training-Guide-2024.docx
[4/324] 下载: Product-List-2024.csv
  ✓ 下载成功: Product-List-2024.csv
[5/324] 下载: Safety-Policy-2025.pdf
  ✓ 下载成功: Safety-Policy-2025.pdf
...
[进度条: ████████████████░░░░░░░░░░░░░░░░░░ 45%]
...
[324/324] 下载: Archive-Final.zip
  ✓ 下载成功: Archive-Final.zip

============================================================
📦 下载完成!
============================================================
✓ 成功: 324
✗ 失败: 0
💾 保存位置: E:\Development\Experiment_Project\WebGetterCC1\downloads

============================================================
✅ 完成
============================================================
```

## 💾 文件夹结构

完成后的文件夹结构:

```
WebGetterCC1/
├── downloads/
│   ├── 2025-Newsletter-January.pdf
│   ├── Monthly-Report-Dec.xlsx
│   ├── Training-Guide-2024.docx
│   ├── Product-List-2024.csv
│   ├── Safety-Policy-2025.pdf
│   ├── ...
│   └── Archive-Final.zip
│
├── logs/
│   └── downloader.log
│
└── downloader_interactive.py
```

## 🔄 常见使用场景

### 场景 1: 用 Ychan 账户下载一次
```
$ .venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200
[浏览器打开] → [MFA 验证] → [下载 200 页内容]
```

### 场景 2: 用不同账户下载
```
$ .venv\Scripts\python.exe downloader_interactive.py --clear-cache
$ .venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 200
[清除旧账户] → [浏览器打开新账户登录] → [MFA 验证] → [下载]
```

### 场景 3: 增量下载
```
$ .venv\Scripts\python.exe downloader_interactive.py --crawl --max-pages 300
[使用缓存快速登录] → [爬取更多页面] → [下载新文件]
```

---

准备好体验了吗? 🚀 查看 `MFA_QUICK_START.md` 立即开始！
