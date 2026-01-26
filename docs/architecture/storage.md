# 存储抽象层详解

## 目录
- [概述](#概述)
- [架构设计](#架构设计)
- [数据模型](#数据模型)
- [存储后端](#存储后端)
- [配置方式](#配置方式)
- [使用示例](#使用示例)
- [最佳实践](#最佳实践)
- [故障排查](#故障排查)

## 概述

存储抽象层是 TrendRadar 的核心基础设施之一，提供了**统一的数据持久化接口**，支持多种存储后端：

- **本地文件系统**：JSON 格式快照
- **SQLite 数据库**：结构化查询和统计
- **S3 兼容云存储**：Cloudflare R2、阿里云 OSS、腾讯云 COS、AWS S3

### 设计目标

1. **接口统一**：上层业务代码无需关心存储后端差异
2. **灵活切换**：通过配置即可切换存储后端
3. **自动检测**：根据运行环境自动选择合适的后端
4. **数据同步**：支持本地与远程数据的双向同步
5. **自动清理**：可配置的数据保留策略

## 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────┐
│                  业务逻辑层                          │
│  (NewsAnalyzer, ReportGenerator, Notification)      │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│              StorageManager (统一接口)               │
│  - 自动选择后端                                     │
│  - 数据同步管理                                     │
│  - 推送记录管理                                     │
└─────────────────────────────────────────────────────┘
                        ↓
┌────────────────┬───────────────┬─────────────────────┐
│ LocalStorage   │ RemoteStorage │ SQLite Mixin        │
│ Backend        │ Backend       │ (数据库能力)         │
│ (本地文件)     │ (S3兼容)      │                     │
└────────────────┴───────────────┴─────────────────────┘
```

### 核心组件

#### 1. StorageManager (`storage/manager.py`)

**职责**：
- 存储后端的选择和初始化
- 环境检测（GitHub Actions / Docker / 本地）
- 统一的存储接口封装
- 数据同步协调

**关键方法**：
```python
class StorageManager:
    # 后端选择
    def get_backend(self) -> StorageBackend

    # 数据操作（委托给后端）
    def save_news_data(self, data: NewsData) -> bool
    def save_rss_data(self, data: RSSData) -> bool
    def get_today_all_data(self, date: Optional[str] = None) -> Optional[NewsData]
    def get_latest_crawl_data(self, date: Optional[str] = None) -> Optional[NewsData]
    def detect_new_titles(self, current_data: NewsData) -> dict

    # 报告生成
    def save_txt_snapshot(self, data: NewsData) -> Optional[str]
    def save_html_report(self, html_content: str, filename: str) -> Optional[str]

    # 推送记录
    def has_pushed_today(self, date: Optional[str] = None) -> bool
    def record_push(self, report_type: str, date: Optional[str] = None) -> bool

    # 维护操作
    def cleanup(self) -> None
    def cleanup_old_data(self, retention_days: int) -> int
    def pull_from_remote(self) -> int
```

#### 2. StorageBackend (`storage/base.py`)

**抽象基类**，定义所有存储后端必须实现的接口：

```python
class StorageBackend(ABC):
    """存储后端抽象基类"""

    @abstractmethod
    def save_news_data(self, data: NewsData) -> bool:
        """保存新闻数据"""
        pass

    @abstractmethod
    def get_today_all_data(self, date: Optional[str] = None) -> Optional[NewsData]:
        """获取当天所有数据（用于 daily 模式）"""
        pass

    @abstractmethod
    def get_latest_crawl_data(self, date: Optional[str] = None) -> Optional[NewsData]:
        """获取最新抓取数据（用于 current 模式）"""
        pass

    @abstractmethod
    def detect_new_titles(self, current_data: NewsData) -> Dict[str, Dict]:
        """检测新增标题"""
        pass

    @abstractmethod
    def save_txt_snapshot(self, data: NewsData) -> Optional[str]:
        """保存 TXT 快照（可选功能）"""
        pass

    @abstractmethod
    def save_html_report(self, html_content: str, filename: str) -> Optional[str]:
        """保存 HTML 报告"""
        pass

    @abstractmethod
    def is_first_crawl_today(self, date: Optional[str] = None) -> bool:
        """检查是否首次抓取"""
        pass

    @abstractmethod
    def cleanup(self) -> None:
        """清理资源"""
        pass

    @abstractmethod
    def cleanup_old_data(self, retention_days: int) -> int:
        """清理过期数据"""
        pass

    # RSS 相关方法
    def save_rss_data(self, data: RSSData) -> bool:
        """保存 RSS 数据"""
        pass

    def get_rss_data(self, date: Optional[str] = None) -> Optional[RSSData]:
        """获取 RSS 数据（当日汇总）"""
        pass

    def get_latest_rss_data(self, date: Optional[str] = None) -> Optional[RSSData]:
        """获取最新 RSS 数据（当前榜单）"""
        pass

    def detect_new_rss_items(self, current_data: RSSData) -> dict:
        """检测新增 RSS 条目"""
        pass
```

## 数据模型

### NewsItem - 新闻条目

```python
@dataclass
class NewsItem:
    """热榜新闻条目"""

    title: str                    # 新闻标题
    source_id: str                # 平台ID（如 zhihu, weibo）
    source_name: str = ""         # 平台名称（运行时使用）
    rank: int = 0                 # 当前排名
    url: str = ""                 # 链接 URL
    mobile_url: str = ""          # 移动端 URL
    crawl_time: str = ""          # 抓取时间（HH:MM）

    # 统计信息（用于分析）
    ranks: List[int] = []         # 历史排名列表
    first_time: str = ""          # 首次出现时间
    last_time: str = ""           # 最后出现时间
    count: int = 1                # 出现次数
    rank_timeline: List[Dict] = [] # 完整排名时间线
```

**示例数据**：
```json
{
  "title": "Python 3.14 发布",
  "source_id": "zhihu",
  "source_name": "知乎",
  "rank": 5,
  "url": "https://zhihu.com/question/12345",
  "mobile_url": "https://zhihu.com/question/12345",
  "crawl_time": "09:30",
  "ranks": [3, 5, 8],
  "first_time": "08:00",
  "last_time": "10:00",
  "count": 3,
  "rank_timeline": [
    {"time": "08:00", "rank": 3},
    {"time": "09:00", "rank": 5},
    {"time": "10:00", "rank": 8}
  ]
}
```

### RSSItem - RSS 条目

```python
@dataclass
class RSSItem:
    """RSS 订阅条目"""

    title: str                    # 文章标题
    feed_id: str                  # RSS 源 ID
    feed_name: str = ""           # RSS 源名称
    url: str = ""                 # 文章链接
    published_at: str = ""        # RSS 发布时间（ISO 格式）
    summary: str = ""             # 摘要/描述
    author: str = ""              # 作者
    crawl_time: str = ""          # 抓取时间（HH:MM）

    # 统计信息
    first_time: str = ""          # 首次抓取时间
    last_time: str = ""           # 最后抓取时间
    count: int = 1                # 抓取次数
```

### NewsData - 新闻数据集合

```python
@dataclass
class NewsData:
    """热榜新闻数据集合"""

    date: str                                # 日期（YYYY-MM-DD）
    crawl_time: str                          # 抓取时间（HH:MM）
    items: Dict[str, List[NewsItem]]         # 按平台分组的新闻
    id_to_name: Dict[str, str] = {}          # ID到名称映射
    failed_ids: List[str] = []               # 失败的平台ID

    def merge_with(self, other: NewsData) -> NewsData:
        """合并另一个 NewsData"""
```

**合并规则**（`merge_with` 方法）：
- 相同 `source_id` + `title` 的新闻合并排名历史
- 更新 `last_time` 和 `count`
- 保留较早的 `first_time`
- 合并 `id_to_name` 和 `failed_ids`

### RSSData - RSS 数据集合

```python
@dataclass
class RSSData:
    """RSS 数据集合"""

    date: str                                # 日期（YYYY-MM-DD）
    crawl_time: str                          # 抓取时间（HH:MM）
    items: Dict[str, List[RSSItem]]          # 按 feed_id 分组的条目
    id_to_name: Dict[str, str] = {}          # ID到名称映射
    failed_ids: List[str] = []               # 失败的 feed_id
```

## 存储后端

### 1. LocalStorageBackend (`storage/local.py`)

**特点**：
- 本地文件系统存储（JSON 格式）
- SQLite 数据库支持（通过 `SQLiteMixin`）
- 扁平化目录结构：`output/类型/日期/文件`

**目录结构**：
```
output/
├── txt/
│   └── 2026-01-22/
│       ├── 09-30.txt      # TXT 快照
│       └── 10-00.txt
├── html/
│   ├── 2026-01-22/
│   │   ├── 09-30.html
│   │   └── 10-00.html
│   └── latest/
│       ├── daily.html     # 最新报告链接
│       ├── current.html
│       └── incremental.html
└── news/
    └── 2026-01-22.db      # SQLite 数据库
```

**SQLite 数据库结构**：

`news` 表（热榜数据）：
```sql
CREATE TABLE news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,              -- 日期（YYYY-MM-DD）
    source_id TEXT NOT NULL,         -- 平台ID
    title TEXT NOT NULL,             -- 标题
    rank INTEGER,                    -- 排名
    url TEXT,                        -- URL
    mobile_url TEXT,                 -- 移动端URL
    crawl_time TEXT NOT NULL,        -- 抓取时间（HH:MM）
    ranks TEXT,                      -- 历史排名（JSON数组）
    first_time TEXT,                 -- 首次出现时间
    last_time TEXT,                  -- 最后出现时间
    count INTEGER DEFAULT 1,         -- 出现次数
    rank_timeline TEXT,              -- 排名时间线（JSON）
    UNIQUE(date, source_id, title, crawl_time)
);
```

`rss` 表（RSS 数据）：
```sql
CREATE TABLE rss (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    feed_id TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT,
    published_at TEXT,
    summary TEXT,
    author TEXT,
    crawl_time TEXT NOT NULL,
    first_time TEXT,
    last_time TEXT,
    count INTEGER DEFAULT 1,
    UNIQUE(date, feed_id, title, crawl_time)
);
```

`push_records` 表（推送记录）：
```sql
CREATE TABLE push_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    pushed_at TEXT NOT NULL,
    UNIQUE(date, report_type)
);
```

### 2. RemoteStorageBackend (`storage/remote.py`)

**特点**：
- S3 兼容的云存储
- 使用 Boto3 库
- 与本地存储相同的目录结构
- 支持数据拉取（`pull_recent_days`）

**支持的云服务商**：
- **Cloudflare R2**：推荐，免费额度大
- **阿里云 OSS**：国内稳定
- **腾讯云 COS**：国内稳定
- **AWS S3**：国际通用

**S3 API 兼容性**：
```python
import boto3
from boto3.session import Session

s3 = session.resource(
    's3',
    endpoint_url=endpoint_url,     # S3 兼容端点
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name=region              # 区域（可选）
)

bucket = s3.Bucket(bucket_name)
bucket.put_object(Key='path/to/file', Body=data)
```

### 3. SQLiteMixin (`storage/sqlite_mixin.py`)

**职责**：
- 提供数据库操作能力
- 被本地和远程存储后端继承
- 实现复杂查询逻辑

**关键方法**：
```python
class SQLiteMixin:
    def _get_db_path(self, date: str) -> str:
        """获取数据库文件路径"""

    def _insert_news(self, data: NewsData) -> bool:
        """插入新闻数据"""

    def _query_all_news(self, date: str) -> Optional[NewsData]:
        """查询所有新闻（daily 模式）"""

    def _query_latest_news(self, date: str) -> Optional[NewsData]:
        """查询最新新闻（current 模式）"""

    def _detect_new_titles(self, current_data: NewsData) -> dict:
        """检测新增标题（incremental 模式）"""

    # RSS 相关
    def _insert_rss(self, data: RSSData) -> bool:
        """插入 RSS 数据"""

    def _query_all_rss(self, date: str) -> Optional[RSSData]:
        """查询所有 RSS 数据"""

    def _detect_new_rss_items(self, current_data: RSSData) -> dict:
        """检测新增 RSS 条目"""

    # 推送记录
    def _has_pushed_today(self, date: str) -> bool:
        """检查是否已推送"""

    def _record_push(self, report_type: str, date: str) -> bool:
        """记录推送"""
```

## 配置方式

### 1. YAML 配置文件 (`config/config.yaml`)

```yaml
storage:
  backend: auto              # 后端类型: auto | local | remote
  formats:
    txt: true                # 是否生成 TXT 快照
    html: true               # 是否生成 HTML 报告
  local:
    data_dir: output         # 本地数据目录
    retention_days: 30       # 本地数据保留天数（0=无限制）
  remote:
    bucket_name: your-bucket
    access_key_id: your-key
    secret_access_key: your-secret
    endpoint_url: https://your-endpoint.com
    region: auto             # 区域（可选）
    retention_days: 90       # 远程数据保留天数
  pull:
    enabled: false           # 是否启动时自动拉取
    days: 7                  # 拉取最近 N 天
```

### 2. 环境变量（Docker/GitHub Actions）

```bash
# 远程存储配置
export S3_BUCKET_NAME="your-bucket"
export S3_ACCESS_KEY_ID="your-key"
export S3_SECRET_ACCESS_KEY="your-secret"
export S3_ENDPOINT_URL="https://your-endpoint.com"
export S3_REGION="auto"

# 本地存储配置
export STORAGE_BACKEND="auto"          # auto | local | remote
export STORAGE_RETENTION_DAYS="30"
export STORAGE_FORMATS_TXT="true"
export STORAGE_FORMATS_HTML="true"

# 拉取配置
export STORAGE_PULL_ENABLED="true"
export STORAGE_PULL_DAYS="7"
```

### 3. 自动后端选择逻辑

```
backend_type="auto"
    ↓
检测运行环境
    ↓
┌─────────────────┬──────────────────┐
│ GitHub Actions  │ Docker / 本地    │
├─────────────────┼──────────────────┤
│ 检查是否配置     │ 使用 local       │
│ 远程存储        │                   │
│   ├─ 有 → remote│                   │
│   └─ 无 → local │                   │
└─────────────────┴──────────────────┘
```

**实现代码** (`manager.py:_resolve_backend_type`):
```python
def _resolve_backend_type(self) -> str:
    """解析实际使用的后端类型"""
    if self.backend_type == "auto":
        if self.is_github_actions():
            if self._has_remote_config():
                return "remote"
            else:
                print("[存储管理器] GitHub Actions 环境但未配置远程存储，使用本地存储")
                return "local"
        else:
            return "local"
    return self.backend_type
```

## 使用示例

### 示例 1：基本使用

```python
from trendradar.storage import get_storage_manager, NewsData

# 获取存储管理器
storage = get_storage_manager()

# 保存数据
news_data = NewsData(
    date="2026-01-22",
    crawl_time="09:30",
    items={...},
    id_to_name={...},
    failed_ids=[]
)
storage.save_news_data(news_data)

# 读取当天所有数据（daily 模式）
all_data = storage.get_today_all_data()

# 读取最新数据（current 模式）
latest_data = storage.get_latest_crawl_data()

# 检测新增（incremental 模式）
new_titles = storage.detect_new_titles(current_data)
```

### 示例 2：通过 AppContext 使用

```python
from trendradar.context import AppContext
from trendradar.core import load_config

# 创建应用上下文
config = load_config()
ctx = AppContext(config)

# 获取存储管理器（自动初始化）
storage = ctx.get_storage_manager()

# 使用存储
storage.save_news_data(...)
```

### 示例 3：远程存储配置

```python
from trendradar.storage import get_storage_manager

# 配置远程存储
storage = get_storage_manager(
    backend_type="remote",
    remote_config={
        "bucket_name": "trendradar-data",
        "access_key_id": "your-access-key",
        "secret_access_key": "your-secret-key",
        "endpoint_url": "https://your-r2-endpoint.r2.cloudflarestorage.com",
        "region": "auto"
    },
    enable_txt=True,
    enable_html=True,
    local_retention_days=30,      # 本地保留30天
    remote_retention_days=90,     # 远程保留90天
)

# 保存数据（自动同步到远程）
storage.save_news_data(news_data)
```

### 示例 4：数据拉取

```python
from trendradar.storage import get_storage_manager

# 配置自动拉取
storage = get_storage_manager(
    pull_enabled=True,
    pull_days=7,          # 拉取最近7天
    remote_config={...}
)

# 手动触发拉取
count = storage.pull_from_remote()
print(f"拉取了 {count} 个文件")
```

### 示例 5：数据清理

```python
from trendradar.storage import get_storage_manager

storage = get_storage_manager(
    local_retention_days=30,   # 本地保留30天
    remote_retention_days=90   # 远程保留90天
)

# 清理过期数据
deleted_count = storage.cleanup_old_data()
print(f"删除了 {deleted_count} 个日期目录")
```

### 示例 6：查询数据

```python
# 读取指定日期的数据
data = storage.get_today_all_data("2026-01-15")

if data:
    print(f"日期: {data.date}")
    print(f"平台数: {len(data.items)}")
    print(f"总新闻数: {data.get_total_count()}")

    # 遍历每个平台
    for source_id, news_list in data.items.items():
        print(f"\n{source_id}: {len(news_list)} 条")

        # 遍历新闻
        for item in news_list:
            print(f"  - {item.title} (排名: {item.rank})")
```

### 示例 7：推送记录管理

```python
from trendradar.storage import get_storage_manager

storage = get_storage_manager()

# 检查今天是否已推送
if storage.has_pushed_today():
    print("今天已推送过")
else:
    # 记录推送
    storage.record_push("daily")
    print("已记录推送")
```

## 最佳实践

### 1. 生产环境配置

**GitHub Actions + Cloudflare R2**：
```yaml
# .github/workflows/crawler.yml
env:
  S3_BUCKET_NAME: ${{ secrets.R2_BUCKET_NAME }}
  S3_ACCESS_KEY_ID: ${{ secrets.R2_ACCESS_KEY_ID }}
  S3_SECRET_ACCESS_KEY: ${{ secrets.R2_SECRET_ACCESS_KEY }}
  S3_ENDPOINT_URL: ${{ secrets.R2_ENDPOINT_URL }}
  STORAGE_BACKEND: remote
  STORAGE_RETENTION_DAYS: 90
```

**Docker + 本地存储**：
```yaml
# docker-compose.yml
environment:
  - STORAGE_BACKEND=local
  - STORAGE_RETENTION_DAYS=30
  - STORAGE_FORMATS_TXT=true
  - STORAGE_FORMATS_HTML=true
volumes:
  - ./output:/app/output
```

### 2. 开发环境配置

```yaml
# config/config.yaml
storage:
  backend: local
  formats:
    txt: true
    html: true
  local:
    data_dir: output
    retention_days: 7     # 开发环境保留7天
```

### 3. 数据备份策略

```python
# 定期备份脚本
import shutil
from datetime import datetime, timedelta

def backup_data():
    """备份最近7天的数据"""
    backup_dir = f"backup/{datetime.now():%Y%m%d}"
    os.makedirs(backup_dir, exist_ok=True)

    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        src = f"output/news/{date}.db"
        if os.path.exists(src):
            shutil.copy2(src, f"{backup_dir}/{date}.db")

backup_data()
```

### 4. 错误处理

```python
from trendradar.storage import get_storage_manager

storage = get_storage_manager()

try:
    # 尝试保存数据
    success = storage.save_news_data(news_data)
    if not success:
        print("保存失败，回退到本地存储")
        storage_local = get_storage_manager(backend_type="local")
        storage_local.save_news_data(news_data)
except Exception as e:
    print(f"存储错误: {e}")
    # 记录错误日志
    # 发送告警通知
```

### 5. 性能优化

```python
# 批量插入优化
def batch_insert_news(news_list: List[NewsItem]):
    """批量插入新闻"""
    storage = get_storage_manager()
    db_path = storage._get_db_path("2026-01-22")

    # 使用事务批量插入
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN TRANSACTION")
        for item in news_list:
            cursor.execute("""
                INSERT INTO news (date, source_id, title, rank, ...)
                VALUES (?, ?, ?, ?, ...)
            """, (item.date, item.source_id, item.title, item.rank, ...))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise
    finally:
        conn.close()
```

## 故障排查

### 问题 1：远程存储连接失败

**症状**：
```
[存储管理器] 远程后端初始化失败: NoCredentialsError()
```

**原因**：
- 环境变量未配置
- 访问密钥错误
- 端点 URL 错误

**解决方法**：
```bash
# 检查环境变量
echo $S3_BUCKET_NAME
echo $S3_ACCESS_KEY_ID
echo $S3_SECRET_ACCESS_KEY
echo $S3_ENDPOINT_URL

# 测试连接
python -c "
import boto3
s3 = boto3.resource('s3',
    endpoint_url='https://your-endpoint.com',
    aws_access_key_id='your-key',
    aws_secret_access_key='your-secret'
)
bucket = s3.Bucket('your-bucket')
print(list(bucket.limit(1)))
"
```

### 问题 2：数据库锁定

**症状**：
```
sqlite3.OperationalError: database is locked
```

**原因**：
- 多个进程同时访问数据库
- 未正确关闭数据库连接

**解决方法**：
```python
# 使用上下文管理器
def safe_query():
    storage = get_storage_manager()
    try:
        data = storage.get_today_all_data()
        return data
    finally:
        storage.cleanup()  # 确保关闭连接
```

### 问题 3：数据未保存

**症状**：
- `save_news_data` 返回 False
- 文件未生成

**调试方法**：
```python
storage = get_storage_manager()

# 检查后端类型
print(f"后端: {storage.backend_name}")

# 检查目录权限
import os
print(f"output 目录可写: {os.access('output', os.W_OK)}")

# 开启详细日志
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 问题 4：数据拉取失败

**症状**：
```
[存储管理器] 无法创建远程后端，拉取失败
```

**解决方法**：
```python
# 检查远程配置
storage = get_storage_manager(
    remote_config={
        "bucket_name": "your-bucket",
        "access_key_id": "your-key",
        "secret_access_key": "your-secret",
        "endpoint_url": "https://your-endpoint.com"
    }
)

# 测试远程连接
try:
    backend = storage._create_remote_backend()
    if backend:
        print("远程后端创建成功")
    else:
        print("远程后端创建失败")
except Exception as e:
    print(f"错误: {e}")
```

## 相关文档

- [通知系统详解](notification.md) - 通知系统架构
- [核心 API 参考](../api/core-apis.md) - AppContext API
- [存储 API 参考](../api/storage-apis.md) - 存储 API 详细说明
- [系统架构概览](overview.md) - 整体架构设计
