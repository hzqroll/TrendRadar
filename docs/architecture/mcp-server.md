# MCP 服务器架构

## 目录
- [概述](#概述)
- [架构设计](#架构设计)
- [工具分类](#工具分类)
- [传输模式](#传输模式)
- [使用方式](#使用方式)
- [开发指南](#开发指南)

## 概述

TrendRadar MCP Server 是基于 **FastMCP 2.0** 的生产级 MCP 工具服务器，提供 **20+ AI 分析工具**，支持多种新闻分析任务。

### 核心特性

- **20+ AI 工具**：覆盖数据查询、分析、搜索、系统管理等
- **双传输模式**：STDIO（本地集成）+ HTTP（远程访问）
- **智能日期解析**：自然语言日期转换
- **热榜 + RSS 合并**：统一的数据访问接口
- **缓存优化**：15 分钟 TTL 缓存
- **完整错误处理**：标准化错误响应

## 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────┐
│                   MCP 客户端层                      │
│   Claude Desktop | Cherry Studio | 其他 AI 客户端   │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│                 FastMCP 2.0 框架层                  │
│  - 工具注册                                         │
│  - 协议处理                                         │
│  - 传输管理 (STDIO/HTTP)                            │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│                    工具实现层                       │
│  ┌──────────┬──────────┬──────────┬──────────┐    │
│  │ 数据查询  │ 高级分析 │ 智能检索 │ 系统管理  │    │
│  │ (3个工具)│ (6个工具)│ (2个工具)│ (4个工具)│    │
│  └──────────┴──────────┴──────────┴──────────┘    │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│                    服务层 (services)                │
│  ┌──────────┬──────────┬──────────┬──────────┐    │
│  │ 数据服务 │ 缓存服务 │ 解析服务 │ 验证服务 │    │
│  └──────────┴──────────┴──────────┴──────────┘    │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│                    数据层                           │
│   SQLite 本地数据库 + 远程存储 (可选)                │
└─────────────────────────────────────────────────────┘
```

### 目录结构

```
mcp_server/
├── server.py              # FastMCP 应用入口
├── services/              # 数据访问层
│   ├── data_service.py    # 数据查询接口
│   ├── parser_service.py  # 文件解析
│   └── cache_service.py   # 缓存层 (15min TTL)
├── tools/                 # 工具实现
│   ├── data_query.py      # 基础数据查询
│   ├── analytics.py       # 高级分析
│   ├── search_tools.py    # 搜索功能
│   ├── config_mgmt.py     # 配置管理
│   ├── storage_sync.py    # 存储同步
│   └── system.py          # 系统操作
└── utils/                 # 工具函数
    ├── date_parser.py     # 日期解析
    ├── validators.py      # 输入验证
    └── errors.py          # 错误定义
```

## 工具分类

### 1. 日期解析工具（推荐优先调用）

**`resolve_date_range`** - 自然语言日期解析

将 "本周"、"最近7天" 等自然语言转换为标准日期范围，确保 AI 模型获得一致的日期。

**使用示例**：
```python
# 用户："分析AI本周的情感倾向"
# AI 调用步骤：
# 1. resolve_date_range("本周")
#    → {"date_range": {"start": "2025-01-20", "end": "2025-01-26"}}
# 2. analyze_sentiment(topic="ai", date_range={...})
```

**返回格式**：
```json
{
  "success": true,
  "expression": "本周",
  "date_range": {
    "start": "2025-01-20",
    "end": "2025-01-26"
  },
  "current_date": "2025-01-26",
  "description": "本周（周一到周日，01-20 至 01-26）"
}
```

### 2. 基础数据查询工具（P0 核心）

#### `get_latest_news`
获取最新一批爬取的新闻数据。

**参数**：
- `platforms`: 平台ID列表（可选）
- `limit`: 返回条数限制（默认50，最大1000）
- `include_url`: 是否包含URL（默认False，节省token）

#### `get_news_by_date`
获取指定日期的新闻数据。

**参数**：
- `date_range`: 日期范围（支持自然语言）
- `platforms`: 平台ID列表（可选）
- `limit`: 返回条数限制
- `include_url`: 是否包含URL

#### `get_trending_topics`
获取热点话题统计。

**参数**：
- `top_n`: 返回TOP N话题（默认10）
- `mode`: "daily"（当日累计）或 "current"（当前榜单）
- `extract_mode`: "keywords"（预设词）或 "auto_extract"（自动提取）

### 3. RSS 数据查询工具

#### `get_latest_rss`
获取最新的 RSS 订阅数据（支持多日查询）。

#### `search_rss`
在 RSS 数据中搜索关键词。

#### `get_rss_feeds_status`
查看 RSS 源状态信息。

### 4. 智能检索工具

#### `search_news`
统一搜索接口，支持多种模式：
- `keyword`: 精确关键词匹配
- `fuzzy`: 模糊内容匹配
- `entity`: 实体名称搜索

#### `find_related_news`
查找相关新闻（支持历史数据，基于相似度）。

### 5. 高级数据分析工具

#### `analyze_topic_trend`
统一话题趋势分析，支持多种模式：
- `trend`: 热度趋势分析
- `lifecycle`: 生命周期分析
- `viral`: 异常热度检测
- `predict`: 话题预测

#### `analyze_data_insights`
统一数据洞察分析：
- `platform_compare`: 平台对比分析
- `platform_activity`: 平台活跃度统计
- `keyword_cooccur`: 关键词共现分析

#### `analyze_sentiment`
分析新闻的情感倾向和热度趋势。

#### `aggregate_news`
跨平台新闻聚合去重。

#### `compare_periods`
时期对比分析（周环比、月环比）。

#### `generate_summary_report`
每日/每周摘要生成。

### 6. 配置与系统管理工具

#### `get_current_config`
获取系统配置（支持分节查询）。

#### `get_system_status`
获取系统运行状态和健康检查。

#### `check_version`
检查版本更新（对比本地与远程）。

#### `trigger_crawl`
手动触发爬取任务（可选持久化）。

### 7. 存储同步工具

#### `sync_from_remote`
从远程存储拉取数据到本地。

#### `get_storage_status`
获取存储配置和状态。

#### `list_available_dates`
列出本地/远程可用日期。

## 传输模式

### STDIO 模式（默认）

**适用场景**：
- Claude Desktop
- Cherry Studio
- 其他支持 MCP STDIO 的客户端

**启动方式**：
```bash
# 使用 pyproject.toml 中的脚本
trendradar-mcp

# 或直接运行
python -m mcp_server.server

# 或使用 uv
uv run python -m mcp_server.server
```

**客户端配置示例**（Claude Desktop）：
```json
{
  "mcpServers": {
    "trendradar": {
      "command": "uv",
      "args": ["--directory", "/path/to/TrendRadar", "run", "python", "-m", "mcp_server.server"]
    }
  }
}
```

### HTTP 模式（生产推荐）

**适用场景**：
- 远程访问
- 多客户端共享
- Web 应用集成

**启动方式**：
```bash
# 使用脚本
./start-http.sh   # Mac/Linux
start-http.bat    # Windows

# 或直接指定参数
python -m mcp_server.server --transport http --host 0.0.0.0 --port 3333
```

**访问端点**：
- HTTP: `http://localhost:3333/mcp`
- WebSocket: `ws://localhost:3333/mcp`

**客户端配置示例**（Claude Desktop HTTP 模式）：
```json
{
  "mcpServers": {
    "trendradar-http": {
      "url": "http://localhost:3333/mcp"
    }
  }
}
```

## 使用方式

### Claude Desktop 集成

**配置文件路径**：
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**配置示例**：
```json
{
  "mcpServers": {
    "trendradar": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/roll/code/github/TrendRadar",
        "run",
        "python",
        "-m",
        "mcp_server.server"
      ]
    }
  }
}
```

### Cherry Studio 集成

参考 `README-Cherry-Studio.md` 文档。

### 对话示例

**用户**：分析AI本周的情感倾向

**Claude**（自动调用工具）：
1. 调用 `resolve_date_range("本周")` → 获取精确日期
2. 调用 `analyze_sentiment(topic="AI", date_range={...})`
3. 基于结果生成分析报告

**用户**：看看最近7天的特斯拉新闻

**Claude**（自动调用工具）：
1. 调用 `resolve_date_range("最近7天")`
2. 调用 `search_news(query="特斯拉", date_range={...})`

## 开发指南

### 添加新工具

1. **创建工具文件** (`tools/new_tool.py`):
```python
from fastmcp import FastMCP
from ..services.data_service import DataService

def register_new_tool(mcp: FastMCP, data_service: DataService):
    """注册新工具"""

    @mcp.tool
    async def new_tool(param1: str, param2: int = 10) -> str:
        """
        新工具描述

        Args:
            param1: 参数1说明
            param2: 参数2说明

        Returns:
            JSON格式结果
        """
        result = await asyncio.to_thread(
            data_service.some_operation,
            param1, param2
        )
        return json.dumps(result, ensure_ascii=False, indent=2)
```

2. **在 `server.py` 中注册**：
```python
from .tools.new_tool import register_new_tool

def run_server(...):
    data_service = DataService(project_root)
    register_new_tool(mcp, data_service)
    mcp.run()
```

### 测试工具

使用 **MCP Inspector** 测试：

```bash
# 安装 Inspector
npm install -g @modelcontextprotocol/inspector

# 连接到 STDIO 模式
mcp-inspector python -m mcp_server.server

# 连接到 HTTP 模式
mcp-inspector http://localhost:3333/mcp
```

### 错误处理

使用标准化错误响应：

```python
from ..utils.errors import MCPError

try:
    result = some_operation()
    return json.dumps({"success": True, "data": result})
except MCPError as e:
    return json.dumps({
        "success": False,
        "error": e.to_dict()
    })
except Exception as e:
    return json.dumps({
        "success": False,
        "error": {
            "code": "INTERNAL_ERROR",
            "message": str(e)
        }
    })
```

## 相关文档

- [系统架构概览](overview.md) - 整体架构
- [存储抽象层详解](storage.md) - 存储系统
- [工具使用教程](../user/usage.md) - 用户使用指南
