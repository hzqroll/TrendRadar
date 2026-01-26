# 系统架构概览

## 目录
- [整体架构](#整体架构)
- [核心模块](#核心模块)
- [数据流](#数据流)
- [设计原则](#设计原则)
- [技术栈](#技术栈)

## 整体架构

TrendRadar 采用**模块化架构**，将不同功能解耦到独立的模块中，通过 `AppContext` 进行依赖注入。

```
┌─────────────────────────────────────────────────────────────┐
│                         用户接口层                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 命令行   │  │ MCP      │  │ HTML     │  │ 通知     │   │
│  │ 入口     │  │ 服务器   │  │ 报告     │  │ 推送     │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    应用上下文层 (AppContext)                 │
│           - 配置管理 - 依赖注入 - 接口统一                   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                          业务逻辑层                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 爬虫     │  │ 核心     │  │ 报告     │  │ AI       │   │
│  │ 模块     │  │ 分析     │  │ 生成     │  │ 分析     │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                                                              │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │   通知调度器         │  │   存储管理器         │        │
│  │ (Notification        │  │ (StorageManager)     │        │
│  │  Dispatcher)         │  │                      │        │
│  └──────────────────────┘  └──────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                          数据持久层                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ 本地     │  │ SQLite   │  │ S3兼容   │                  │
│  │ 文件     │  │ 数据库   │  │ 远程     │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└─────────────────────────────────────────────────────────────┘
```

## 核心模块

### 1. 应用上下文 (`AppContext`)

**位置**: `trendradar/context.py`

**职责**:
- 中央配置管理和依赖注入容器
- 消除全局变量，提高可测试性
- 提供统一的操作接口

**主要接口**:
```python
class AppContext:
    # 配置访问
    @property
    def timezone(self) -> str
    @property
    def platforms(self) -> List[Dict]

    # 时间操作
    def get_time(self) -> datetime
    def format_date(self) -> str

    # 存储操作
    def get_storage_manager(self) -> StorageManager

    # 数据处理
    def count_frequency(...) -> Tuple[List[Dict], int]
    def prepare_report(...) -> Dict

    # 报告生成
    def generate_html(...) -> str
    def render_html(...) -> str

    # 通知内容渲染
    def render_feishu(...) -> str
    def render_dingtalk(...) -> str
    def split_content(...) -> List[str]

    # 通知发送
    def create_notification_dispatcher(self) -> NotificationDispatcher
    def create_push_manager(self) -> PushRecordManager
```

### 2. 数据抓取 (`crawler/`)

**模块组成**:
- `fetcher.py` - newsnow API 客户端
- `rss/fetcher.py` - RSS feed 抓取器
- `rss/parser.py` - RSS 解析器

**数据源**:
- 11+ 中文社交媒体平台热榜
- RSS 订阅源（可配置）

### 3. 核心分析 (`core/`)

**模块组成**:
- `analyzer.py` - 加权排名计算
- `frequency.py` - 关键词匹配（4种语法）
- `config.py` - 多账号配置解析
- `data.py` - 数据结构转换
- `loader.py` - YAML 配置加载

**关键词语法**:
```
华为          # 正常词：基本匹配
+手机         # 必需词：必须包含
!广告         # 过滤词：排除
@10           # 数量限制：最多10条
```

### 4. 报告生成 (`report/`)

**模块组成**:
- `formatter.py` - 文本报告格式化
- `html.py` - HTML 报告生成
- `generator.py` - 报告生成逻辑
- `helpers.py` - 报告辅助函数
- `rss_html.py` - RSS HTML 生成

**报告模式**:
- `daily` - 当日汇总（所有匹配新闻 + 新增区域）
- `current` - 当前榜单（当前排名 + 新增区域）
- `incremental` - 增量模式（仅新增，零重复）

### 5. 通知系统 (`notification/`)

**重点模块** - 详见 [通知系统详解](notification.md)

**模块组成**:
- `dispatcher.py` - 通知调度器
- `senders.py` - 9+ 渠道发送器
- `formatters.py` - 平台特定格式化
- `splitter.py` - 消息分批处理
- `renderer.py` - 消息渲染工具
- `batch.py` - 批次大小管理
- `push_manager.py` - 时间窗口控制

**支持渠道**:
1. 飞书 (29KB)
2. 钉钉 (20KB)
3. 企业微信 (4KB)
4. Telegram
5. 邮件 (SMTP)
6. ntfy
7. Bark
8. Slack
9. 通用 Webhook (Discord, Matrix, IFTTT 等)

### 6. 存储抽象 (`storage/`)

**重点模块** - 详见 [存储抽象层详解](storage.md)

**模块组成**:
- `manager.py` - 存储管理器（统一接口）
- `local.py` - 本地文件存储
- `remote.py` - S3 兼容远程存储
- `sqlite_mixin.py` - SQLite 数据库支持
- `base.py` - 存储基类

**存储能力**:
- 本地文件系统（JSON 格式）
- SQLite 数据库（结构化查询）
- S3 兼容云存储（R2/OSS/COS/S3）
- 自动数据同步
- 自动清理过期数据

### 7. AI 分析 (`ai/`)

**模块组成**:
- `client.py` - LiteLLM 客户端封装
- `analyzer.py` - 新闻分析器
- `translator.py` - 多语言翻译
- `formatter.py` - AI 输出格式化

**LiteLLM 集成**:
- 支持 100+ 模型：DeepSeek, OpenAI, Gemini, Claude 等
- 统一的 API 调用接口
- 自动重试和错误处理

### 8. MCP 服务器 (`mcp_server/`)

**位置**: `mcp_server/server.py`

**传输模式**:
- STDIO - 与 Claude Desktop、Cherry Studio 等集成
- HTTP - 远程访问（生产环境）

**工具分类** (20+ 工具):
1. **日期解析** (1个)
   - `resolve_date_range` - 自然语言日期解析

2. **基础数据查询** (3个)
   - `get_latest_news` - 获取最新新闻
   - `get_news_by_date` - 按日期查询
   - `get_trending_topics` - 热点话题统计

3. **RSS 数据查询** (3个)
   - `get_latest_rss` - 获取最新 RSS
   - `search_rss` - 搜索 RSS
   - `get_rss_feeds_status` - RSS 源状态

4. **智能检索** (2个)
   - `search_news` - 统一新闻搜索
   - `find_related_news` - 相关新闻查找

5. **高级数据分析** (6个)
   - `analyze_topic_trend` - 话题趋势分析
   - `analyze_data_insights` - 数据洞察分析
   - `analyze_sentiment` - 情感倾向分析
   - `aggregate_news` - 跨平台新闻聚合
   - `compare_periods` - 时期对比分析
   - `generate_summary_report` - 摘要生成

6. **配置与系统管理** (4个)
   - `get_current_config` - 获取系统配置
   - `get_system_status` - 系统状态
   - `check_version` - 版本检查
   - `trigger_crawl` - 手动触发爬取

7. **存储同步** (3个)
   - `sync_from_remote` - 从远程拉取数据
   - `get_storage_status` - 存储状态
   - `list_available_dates` - 列出可用日期

## 数据流

### 主流程 (`__main__.py`)

```
1. 加载配置 (load_config)
   ↓
2. 创建 AppContext
   ↓
3. 初始化 DataFetcher
   ↓
4. 抓取数据 (crawl_websites)
   ├─→ newsnow API (热榜)
   └─→ RSS feeds (订阅源)
   ↓
5. 保存到存储后端
   ├─→ SQLite 数据库
   ├─→ 本地文件 (JSON)
   └─→ 远程存储 (可选)
   ↓
6. 关键词过滤 (count_frequency)
   ├─→ 加载 frequency_words.txt
   ├─→ 匹配规则应用
   └─→ 权重计算
   ↓
7. AI 分析（如果启用）
   ├─→ 调用 LiteLLM
   └─→ 生成分析结果
   ↓
8. 生成报告
   ├─→ HTML 报告
   └─→ 文本报告
   ↓
9. 发送通知（如果启用）
   ├─→ 渲染消息内容
   ├─→ 分批处理
   └─→ 多渠道分发
   ↓
10. 清理资源
    ├─→ 关闭数据库连接
    └─→ 清理过期数据
```

### 数据转换流程

```
原始数据 (newsnow API)
   ↓
NewsData (标准化数据结构)
   ↓
StorageManager.save_news_data()
   ↓
┌─────────────┬──────────────┬─────────────────┐
│ SQLite DB   │ 本地文件     │ 远程存储        │
│ (结构化)    │ (JSON 快照)  │ (S3 兼容)       │
└─────────────┴──────────────┴─────────────────┘
   ↓
查询和分析
   ↓
报告生成 / 通知发送
```

## 设计原则

### 1. 依赖注入

通过 `AppContext` 消除全局状态：
```python
# 不好的做法（全局变量）
CONFIG = load_config()

def get_time():
    return get_configured_time(CONFIG["TIMEZONE"])

# 好的做法（依赖注入）
class AppContext:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def get_time(self) -> datetime:
        return get_configured_time(self.timezone)
```

### 2. 单一职责

每个模块只负责一个特定功能：
- `crawler/` - 只负责数据抓取
- `storage/` - 只负责数据持久化
- `notification/` - 只负责消息发送

### 3. 接口统一

存储管理器提供统一接口：
```python
storage = ctx.get_storage_manager()

# 统一接口，后端透明
storage.save_news_data(data)
storage.get_news_data(date)
storage.detect_new_titles()
```

### 4. 可扩展性

**添加新通知渠道**:
1. 在 `senders.py` 添加发送函数
2. 在 `dispatcher.py` 注册
3. 在 `config.yaml` 添加配置

**添加新存储后端**:
1. 继承 `StorageBackend` 基类
2. 实现必需方法
3. 在 `StorageManager` 中注册

### 5. 配置驱动

所有行为通过配置控制：
- YAML 配置文件
- 环境变量覆盖（Docker/GitHub Actions）
- 多账号支持（`;` 分隔符）

## 技术栈

### 核心依赖

| 依赖 | 版本 | 用途 |
|------|------|------|
| Python | >= 3.10 | 运行环境 |
| FastMCP | >= 2.12.0 | MCP 服务器框架 |
| LiteLLM | >= 1.57.0 | AI 模型抽象 |
| Boto3 | >= 1.35.0 | S3 兼容存储 |
| Requests | >= 2.32.5 | HTTP 客户端 |
| PyYAML | >= 6.0.3 | 配置解析 |
| Pytz | >= 2025.2 | 时区处理 |
| Feedparser | >= 6.0.0 | RSS 解析 |
| Websockets | >= 13.0 | WebSocket 支持 |
| Tenacity | >= 8.0.0 | 重试机制 |

### 外部服务

1. **newsnow API** - 热榜数据源
2. **LiteLLM 支持的模型** - AI 分析
3. **S3 兼容存储** - 云存储
4. **通知渠道** - 各平台 webhook/API

## 相关文档

- [存储抽象层详解](storage.md) - 存储系统深入说明
- [通知系统详解](notification.md) - 通知系统深入说明
- [MCP 服务器架构](mcp-server.md) - MCP 工具服务器说明
- [核心 API 参考](../api/core-apis.md) - AppContext API 详细说明
