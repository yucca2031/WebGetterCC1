# SharePoint 下载器 - 架构设计文档

## 系统架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                    SharePoint Downloader                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
        ┌────────────────────────────────────────────────┐
        │            CLI Interface (main.py)             │
        │  - 命令行参数解析                              │
        │  - 用户交互                                    │
        │  - 操作分发                                    │
        └────────────────────┬─────────────────────────┘
                             ↓
            ┌────────────────────────────────────┐
            │   SharePointDownloaderApp Class    │
            │  - 应用协调                        │
            │  - 流程管理                        │
            │  - 错误处理                        │
            └────────────┬─────────────────────┘
                         ↓
        ┌────────────────┴────────────────────┐
        ↓                                      ↓
  ┌──────────────┐              ┌──────────────────────┐
  │ Authenticator│              │ SharePointClient     │
  │              │              │                      │
  │- Azure AD    │              │- Graph API 调用      │
  │  认证        │              │- 数据获取            │
  │- Token 管理  │              │- API 交互            │
  └──────────────┘              └──────────────────────┘
        ↓                              ↓
   [获取Token]         ┌─────────────────┴──────────────┐
        ↓              ↓                                ↓
  [Azure AD]    [站点/列表]                      [文件/附件]
                [页面内容]
```

## 模块结构

### 1. **config/config.py** - 配置管理
```
功能:
  ✓ 加载环境变量
  ✓ 定义API端点
  ✓ 配置参数默认值
  ✓ 应用全局配置

关键变量:
  - AZURE_AD_ENDPOINT: Azure认证端点
  - GRAPH_API_ENDPOINT: Microsoft Graph API端点
  - SHAREPOINT_SITE_URL: SharePoint站点URL
  - DOWNLOAD_PATH: 文件保存路径
  - MAX_WORKERS: 并发下载线程数
```

### 2. **src/auth.py** - 身份认证
```
类: SharePointAuthenticator
  
方法:
  - get_access_token(): 获取Azure AD访问令牌
  - get_auth_headers(): 获取包含认证信息的请求头
  - refresh_token_if_needed(): 检查并刷新令牌

流程:
  客户端凭证 → Azure AD → 访问令牌 → API请求
```

### 3. **src/sharepoint_client.py** - SharePoint API客户端
```
类: SharePointClient
  
核心方法:
  - get_site_id(): 获取SharePoint站点ID
  - get_drive_id(): 获取文档库ID
  - get_files_in_drive(): 获取驱动器中的文件
  - get_lists(): 获取列表
  - get_items_from_list(): 获取列表项
  - get_attachments(): 获取附件
  - get_all_pages(): 获取所有页面
  - download_file(): 下载文件内容

特性:
  ✓ 自动重试机制
  ✓ 分页处理
  ✓ 错误恢复
  ✓ 会话复用
```

### 4. **src/downloader.py** - 文件下载管理器
```
类: FileDownloadManager
  
核心方法:
  - download_file(): 下载单个文件
  - download_files_from_drive(): 递归下载驱动器
  - download_attachments(): 下载附件
  - download_pages(): 下载页面
  - download_all(): 下载所有内容

特性:
  ✓ 文件去重（避免重复下载）
  ✓ 目录自动创建
  ✓ 安全文件名处理
  ✓ 递归文件夹处理
  ✓ 下载统计
  ✓ HTML页面生成
```

### 5. **src/utils.py** - 工具函数
```
类和函数:
  - Statistics: 统计信息管理
  - format_size(): 格式化文件大小
  - get_directory_size(): 计算目录大小
  - cleanup_old_files(): 清理旧文件
  - validate_configuration(): 验证配置
  - print_summary(): 打印统计摘要
```

### 6. **main.py** - 主应用入口
```
类: SharePointDownloaderApp
  
方法:
  - initialize(): 初始化应用
  - download_documents(): 下载文档
  - download_pages(): 下载页面
  - download_attachments(): 下载附件
  - download_all(): 下载所有内容
  - list_*(): 列出各类内容

CLI命令:
  - --download-all
  - --download-documents
  - --download-pages
  - --download-attachments
  - --list-sites
  - --list-lists
  - --list-pages
  - --list-files
```

## 数据流

### 下载流程

```
用户命令
    ↓
CLI解析 (main.py)
    ↓
应用初始化 (SharePointDownloaderApp)
    ├→ 获取访问令牌 (Authenticator)
    └→ 获取站点信息 (SharePointClient)
    ↓
获取内容列表 (SharePointClient)
    ├→ get_files_in_drive()
    ├→ get_all_pages()
    └→ get_lists()
    ↓
下载内容 (FileDownloadManager)
    ├→ 文件下载
    ├→ 页面下载
    └→ 附件下载
    ↓
保存到本地
    ├→ 创建目录
    ├→ 写入文件
    └→ 更新统计
    ↓
完成报告
```

## 认证流程 (OAuth 2.0 客户端凭证流)

```
应用
  ↓
  请求令牌: POST /oauth2/v2.0/token
    - client_id
    - client_secret
    - scope: https://graph.microsoft.com/.default
  ↓
Azure AD
  ↓
  验证客户端凭证
  ↓
  返回访问令牌 (access_token)
  ↓
应用
  ↓
  使用令牌调用 Graph API
  GET /sites/{site-id}/...
  Header: Authorization: Bearer {access_token}
  ↓
Microsoft Graph API
  ↓
  返回请求数据
```

## API 调用流程

### 获取文件列表

```
1. 初始化请求
   GET /v1.0/drives/{drive-id}/items/root/children
   
2. 响应分页处理
   如果 @odata.nextLink 存在
   → 继续请求下一页
   
3. 解析文件项
   {
     "id": "...",
     "name": "filename",
     "folder": {...}  // 如果是文件夹
   }
```

### 下载文件

```
1. 获取文件内容 URL
   GET /v1.0/drives/{drive-id}/items/{item-id}/content
   
2. 返回文件二进制数据
   
3. 保存到本地文件
   write(content)
```

## 错误处理策略

```
API错误
    ↓
┌─────────────────────────────────┐
│ 是否可重试？ (429, 500-504)      │
└─────────────────────────────────┘
    ↙ 是                  ↘ 否
   ↓                      ↓
重试 (MAX_RETRIES)      记录错误
   ↓                      ↓
延迟 (RETRY_DELAY)      继续处理
   ↓                      下一项
成功/失败
```

## 并发策略

```
ThreadPoolExecutor(max_workers=MAX_WORKERS)

下载任务队列
    ↓
┌──────┬──────┬──────┬──────┬──────┐
│线程1 │线程2 │线程3 │线程4 │线程5 │
└──────┴──────┴──────┴──────┴──────┘
    ↓
并发下载文件
    ↓
保存到本地

优点:
  ✓ 充分利用网络带宽
  ✓ 减少总下载时间
  ✓ 对服务器压力均衡
```

## 存储结构

```
downloads/
├── Documents/          # 文档库中的文件
│   ├── folder1/
│   │   └── file.docx
│   └── file.xlsx
├── Pages/              # SharePoint页面
│   ├── Homepage.html
│   └── About.html
├── Attachments/        # 列表项附件
│   ├── List1/
│   │   ├── attachment1.pdf
│   │   └── attachment2.jpg
│   └── List2/
│       └── file.zip
└── Statistics.json     # 下载统计
```

## 安全考虑

### 认证安全
```
✓ 使用 Azure AD OAuth 2.0
✓ 客户端凭证安全存储在 .env 文件
✓ .env 文件不提交到版本控制
✓ HTTPS 加密通信
```

### 数据安全
```
✓ 使用官方 Microsoft Graph API
✓ 权限最小化原则
✓ 文件名净化（移除危险字符）
✓ 访问权限检查
```

### 操作安全
```
✓ 详细的日志记录
✓ 错误处理和恢复
✓ 文件完整性检查（可扩展）
✓ 操作审计
```

## 性能优化

### 当前优化
```
✓ 会话复用 (HTTPAdapter)
✓ 连接池管理
✓ 并发下载
✓ 自动重试
✓ 分页处理大数据集
```

### 可能的改进
```
1. 缓存机制
   - 缓存文件列表
   - 缓存页面内容
   
2. 增量下载
   - 只下载新文件
   - 记录上次下载时间戳
   
3. 压缩传输
   - 启用GZIP压缩
   - 减少网络传输
   
4. 本地索引
   - 建立本地数据库
   - 快速查询已下载文件
```

## 扩展性

### 支持的扩展点

1. **自定义下载策略**
   ```python
   class CustomDownloadManager(FileDownloadManager):
       def download_file(self, ...):
           # 自定义逻辑
   ```

2. **新的数据源**
   ```python
   class TeamsClient(SharePointClient):
       # Teams文件下载
   ```

3. **自定义存储**
   ```python
   class S3StorageManager:
       # 上传到AWS S3
   ```

4. **数据处理管道**
   ```python
   class DataProcessor:
       # OCR, 分类, 标记等
   ```

## 依赖关系

```
requests          ← HTTP通信
  └─ urllib3      ← 连接管理
  
python-dotenv     ← 环境变量管理

标准库:
  - logging       ← 日志
  - pathlib       ← 路径管理
  - concurrent    ← 并发
  - json          ← 数据序列化
  - datetime      ← 时间处理
```

## 版本升级路径

```
v1.0.0 (当前)
  ├─ 基础功能
  ├─ 文档下载
  ├─ 页面下载
  └─ 附件下载

v1.1.0 (计划)
  ├─ 增量下载
  ├─ 文件过滤
  └─ 配置向导

v1.2.0 (计划)
  ├─ GUI界面
  ├─ 定时任务
  └─ 云存储支持

v2.0.0 (未来)
  ├─ Teams集成
  ├─ OneDrive支持
  └─ REST API
```

---

**最后更新**: 2024年1月
**维护者**: SharePoint Downloader Team
