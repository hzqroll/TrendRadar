# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**TrendRadar** is a Python-based news aggregation and monitoring system that:
- Fetches trending topics from 11+ Chinese social media platforms via the newsnow API
- Filters content by user-defined keywords with advanced syntax
- Applies weighted ranking algorithms (rank/frequency/hotness)
- Sends notifications to 8+ channels (Feishu, Telegram, Email, Bark, Slack, etc.)
- Provides AI-powered analysis and translation via LiteLLM (100+ model support)
- Stores data locally and optionally syncs to S3-compatible remote storage (R2/OSS/COS/S3)
- Provides AI analysis tools via MCP (Model Context Protocol) server

**Current Version:** v5.3.0

**Architecture:**
- `trendradar/` - Main Python package (modular, refactored from monolithic design)
- `mcp_server/` - FastMCP 2.0 server with 13+ AI analysis tools

## Development Commands

### Setup

```bash
# Mac/Linux
./setup-mac.sh

# Windows
setup-windows.bat
```

These scripts:
1. Install UV (fast Python package manager) if needed
2. Create virtual environment at `.venv/`
3. Install dependencies from `pyproject.toml`

### Running the Application

```bash
# Main crawler (module execution)
python -m trendradar

# Or after installation
trendradar

# MCP server (STDIO mode - for Claude Desktop, Cherry Studio, etc.)
uv run python -m mcp_server.server
# Or after installation
trendradar-mcp

# MCP server (HTTP mode - for remote access)
./start-http.sh   # Mac/Linux
start-http.bat    # Windows
```

### Docker

```bash
# Build image
docker build -f docker/Dockerfile -t trendradar .

# Run container
docker run -d --name trend-radar \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/output:/app/output \
  wantcat/trendradar:latest

# Container management (inside container)
docker exec -it trend-radar python docker/manage.py status  # Check status
docker exec -it trend-radar python docker/manage.py run     # Manual run
docker exec -it trend-radar python docker/manage.py logs    # View logs
docker exec -it trend-radar python docker/manage.py start_webserver  # Start web server
```

Docker environment variables override `config.yaml` settings. See `docker/.env` for examples.

## Architecture Overview

### Data Flow

```
newsnow API → DataFetcher → Keyword Filtering → Weight Calculation
→ Report Generation → Multi-channel Notifications → File Storage (output/)
                                           ↓
                                   Remote Storage (S3-compatible, optional)
```

### Package Structure

The `trendradar/` package is organized into functional modules:

```
trendradar/
├── __init__.py           # Package init, exports AppContext and __version__
├── __main__.py           # Entry point: main() function
├── context.py            # AppContext: Central configuration and dependency injection
├── ai/                   # AI analysis and translation (LiteLLM)
│   ├── analyzer.py       # AIAnalyzer: News analysis
│   ├── client.py         # AIClient: LiteLLM wrapper
│   ├── formatter.py      # AI output formatting
│   └── translator.py     # AITranslator: Multi-language translation
├── core/                 # Core business logic
│   ├── analyzer.py       # Weight calculation, statistics
│   ├── config.py         # Multi-account config parsing
│   ├── data.py           # Data structures and conversion
│   ├── frequency.py      # Keyword matching with 4 syntax types
│   └── loader.py         # Config loading from YAML
├── crawler/              # Data fetching
│   ├── fetcher.py        # DataFetcher: newsnow API client
│   └── rss/              # RSS feed support
│       ├── fetcher.py    # RSS feed fetcher
│       └── parser.py     # RSS parser
├── notification/         # Multi-channel notification dispatch
│   ├── batch.py          # Batch size management
│   ├── dispatcher.py     # NotificationDispatcher: Main dispatch logic
│   ├── formatters.py     # Platform-specific message formatting
│   ├── push_manager.py   # PushRecordManager: Time window control
│   ├── renderer.py       # Message rendering utilities
│   ├── senders.py        # Individual channel senders (8+ channels)
│   └── splitter.py       # Message splitting for size limits
├── report/               # Report generation
│   ├── formatter.py      # Text report formatting
│   ├── generator.py      # Report generation logic
│   ├── helpers.py        # Report utilities
│   ├── html.py           # HTML report generation
│   └── rss_html.py       # RSS-specific HTML generation
├── storage/              # Data persistence
│   ├── base.py           # Storage base classes
│   ├── local.py          # Local file storage (output/ directory)
│   ├── manager.py        # StorageManager: Unified storage interface
│   ├── remote.py         # S3-compatible remote storage
│   ├── sqlite_mixin.py   # SQLite database support
│   └── schema.sql        # Database schema
└── utils/                # Utilities
    ├── time.py           # Timezone handling (Beijing timezone)
    └── url.py            # URL utilities
```

### Core Components

#### 1. Main Entry Point (`trendradar/__main__.py`)

**Key Classes:**
- `NewsAnalyzer` - Main analysis orchestrator with mode strategies
- `check_version_update()` - Version checking against GitHub

**Execution Flow:**
1. Load config via `load_config()` from `trendradar.core.loader`
2. Create `AppContext` with config
3. Initialize `DataFetcher` from `trendradar.crawler`
4. Fetch data from newsnow API
5. Filter by keywords using `trendradar.core.frequency`
6. Calculate weights using `trendradar.core.analyzer`
7. Generate reports via `trendradar.report`
8. Dispatch notifications via `trendradar.notification`
9. Store data via `trendradar.storage`

#### 2. AppContext (`trendradar/context.py`)

**Purpose:** Central dependency injection, eliminates global CONFIG variable.

**Key Methods:**
- Time operations: `get_time()`, `format_date()`, `format_time_filename()`
- Storage: `get_storage_manager()` - Returns local or S3 storage
- Reports: `generate_html_report()`, `render_html_content()`
- Notifications: `render_feishu_content()`, `render_dingtalk_content()`, `split_content_into_batches()`

#### 3. Keyword Matching (`trendradar/core/frequency.py`)

**Keyword Syntax** (in `config/frequency_words.txt`):
- `华为` - Normal word: Basic matching
- `+手机` - Required word: Must include
- `!广告` - Filter word: Exclude
- `@10` - Quantity limit: Max 10 items
- Blank lines separate word groups for independent statistics

**Key Functions:**
- `load_frequency_words()` - Parse keyword file with 4 syntax types
- `matches_word_groups()` - Match news against keyword groups

#### 4. Weight Algorithm (`trendradar/core/analyzer.py`)

Three-factor scoring (sums to 1.0):
- Rank weight (default 0.6): Σ(11 - min(rank, 10)) / count
- Frequency weight (default 0.3): min(count, 10) × 10
- Hotness weight (default 0.1): (high_rank_count / total_count) × 100

#### 5. Notification Dispatcher (`trendradar/notification/dispatcher.py`)

**Supported Channels:**
1. Feishu (batch size: 29KB)
2. DingTalk (batch size: 20KB)
3. Enterprise WeChat (batch size: 4KB)
4. Telegram
5. Email (SMTP, auto-detects 10+ providers)
6. ntfy (open-source push service)
7. Bark (iOS-only APNs-based push)
8. Slack
9. Generic Webhook (Discord, Matrix, IFTTT, etc.)

**Multi-Account Support:**
- Separate accounts with `;` delimiter
- Example: `FEISHU_WEBHOOK_URL=url1;url2;url3`
- Validates paired configs (e.g., Telegram token + chat_id)

#### 6. AI Analysis (`trendradar/ai/`)

**LiteLLM Integration** (v5.0.0+):
- Supports 100+ models: DeepSeek, OpenAI, Gemini, Claude, etc.
- Configured via environment variables:
  - `AI_ANALYSIS_ENABLED=true/false`
  - `AI_API_KEY`
  - `AI_MODEL=deepseek/deepseek-chat` (LiteLLM format: provider/model)
  - `AI_API_BASE` (optional, for custom endpoints)

**Features:**
- `AIAnalyzer` - News summarization and insight generation
- `AITranslator` - Multi-language translation

#### 7. Storage (`trendradar/storage/`)

**Local Storage:**
- Hierarchical structure: `output/YYYY年MM月DD日/txt/HH时MM分.txt`
- JSON format with platform IDs, titles, ranks, URLs

**Remote Storage (optional):**
- S3-compatible protocol (R2/OSS/COS/S3)
- Configured via environment variables:
  - `S3_ENDPOINT_URL`
  - `S3_BUCKET_NAME`
  - `S3_ACCESS_KEY_ID`
  - `S3_SECRET_ACCESS_KEY`
  - `S3_REGION`

**StorageManager** (`trendradar/storage/manager.py`):
- Unified interface for local and remote storage
- Automatic sync if remote storage configured

#### 8. MCP Server (`mcp_server/`)

**Structure:**
```
mcp_server/
├── server.py              # FastMCP 2.0 application entry point
├── services/              # Data access layer
│   ├── data_service.py    # Data query interface
│   ├── parser_service.py  # File parsing logic
│   └── cache_service.py   # Caching layer (15-min TTL)
├── tools/                 # MCP tool implementations
│   ├── data_query.py      # Basic query tools
│   ├── analytics.py       # Advanced analytics
│   ├── search_tools.py    # Search functionality
│   ├── config_mgmt.py     # Config management
│   ├── storage_sync.py    # Storage sync operations
│   └── system.py          # System operations
└── utils/                 # Utilities
    ├── date_parser.py     # Date parsing
    ├── validators.py      # Input validation
    └── errors.py          # Error definitions
```

**13+ MCP Tools:**
- Data Query: `get_latest_news`, `get_news_by_date`, `get_trending_topics`
- Analytics: `analyze_topic_trend`, `analyze_data_insights`, `analyze_sentiment`, `find_similar_news`, `generate_summary_report`
- Search: `search_news`, `search_related_news_history`
- System: `get_current_config`, `get_system_status`, `trigger_crawl`
- Storage: `sync_to_storage` (remote storage sync)

**Transport Modes:**
- STDIO: Direct AI client integration (default)
- HTTP: Remote access on `http://localhost:3333/mcp`

### Configuration Files

#### `config/config.yaml`
Main configuration with sections:
- `app` - Version checking, timezone settings
- `crawler` - Request interval, proxy settings, enable/disable
- `report` - Mode, ranking threshold, sorting preferences, display mode
- `notification` - Webhooks, batch sizes, time window controls
- `weight` - Algorithm tuning (rank/frequency/hotness weights)
- `platforms` - 11 default platform IDs and names

**Environment Variable Override** (v3.0.5+):
Docker/GitHub Actions users can override YAML settings via environment variables:
- `ENABLE_CRAWLER=true`
- `REPORT_MODE=daily`
- `MAX_NEWS_PER_KEYWORD=10`
- `AI_ANALYSIS_ENABLED=true`
- `AI_MODEL=deepseek/deepseek-chat`
- etc.

#### `config/frequency_words.txt`
Keyword filtering configuration. See syntax examples above.

### Report Modes

Configured in `config.yaml` under `report.mode`:
- `daily` - All matching news from today + new items section
- `current` - Current ranking snapshot + new items section
- `incremental` - Only new items (zero duplicates)

### Display Modes

Configured in `config.yaml` under `report.display_mode`:
- `merged` - All platforms merged together (default)
- `platform_grouped` - Grouped by platform (v4.6.0+)

### Timezone

All times use Beijing timezone (`Asia/Shanghai`) by default. Configurable in `config.yaml` under `app.timezone`.

## Development Patterns

### When Modifying Code

1. **Modular architecture** - Code is organized in functional modules under `trendradar/`

2. **Maintain YAML compatibility** - Users customize heavily, avoid breaking changes

3. **Test notification limits** - Each platform has different message size caps (see NotificationDispatcher)

4. **Consider timezone** - All times in configured timezone (default Beijing)

5. **Respect environment variable priority** - Docker/GitHub Actions overrides take precedence over YAML

6. **Use AppContext for dependencies** - Avoid global variables, inject config via AppContext

### When Adding Features

1. **Update MCP tools** if adding new data analysis capabilities (tools in `mcp_server/tools/`)

2. **Document in both READMEs** - Update both `README.md` (Chinese) and `README-EN.md` (English)

3. **Add environment variable overrides** for Docker compatibility

4. **Test both STDIO and HTTP** MCP modes

5. **Include example in `frequency_words.txt`** if adding keyword syntax

6. **Consider multi-account support** - Use `parse_multi_account_config()` for new channels

### Code Style

- Modular package structure under `trendradar/`
- Type hints throughout (`Dict`, `List`, `Optional`)
- Dependency injection via AppContext
- Error handling with try-except
- No external frameworks (Flask/Django/etc.) - pure Python
- LiteLLM for AI model abstraction

## Deployment Methods

### GitHub Actions (recommended for beginners)

1. Fork repository
2. Add webhooks to Settings → Secrets and variables → Actions
3. Automatic hourly runs via `.github/workflows/crawler.yml`
4. Commits output data back to repo

### Docker (self-hosted)

- Official image: `wantcat/trendradar:latest`
- Multi-arch support (amd64/arm64)
- Volume mounts for config and output persistence
- Cron scheduling via `CRON_SCHEDULE` environment variable
- Optional web server for browsing reports (port 8080)

### Local Python (developers)

- `python -m trendradar` or `trendradar` (after installation)
- Requires manual scheduling (cron/Task Scheduler)

## Security

**Webhook Protection:**
- NEVER commit webhooks to repository
- Fork users: Store in GitHub Secrets, NOT in `config.yaml`
- Webhook exposure leads to spam notifications and security risks

**Multi-Account Configuration:**
- Use `;` delimiter for multiple accounts
- Paired configs must have matching counts (e.g., Telegram token and chat_id)

## Testing

No formal test suite. Testing relies on:
1. GitHub Actions validation on schedule
2. Manual testing and user reports via Issues
3. MCP Inspector for tool testing
4. Docker container testing with `docker/manage.py` commands

## Key Dependencies

From `pyproject.toml`:
- `requests>=2.32.5` - HTTP client
- `pytz>=2025.2` - Timezone handling
- `PyYAML>=6.0.3` - Configuration parsing
- `fastmcp>=2.12.0` - MCP server framework
- `websockets>=13.0` - WebSocket support
- `feedparser>=6.0.0` - RSS feed parsing
- `boto3>=1.35.0` - S3-compatible storage
- `litellm>=1.57.0` - AI model abstraction (100+ models)

## Important Notes

- The project targets Chinese social media platforms
- Version checking fetches from GitHub (can be disabled in config)
- Beijing timezone is default (configurable)
- Newsnow API: `https://newsnow.busiyi.world/api/s?id={platform_id}&latest`
- Request interval: 1000ms (configurable in `config.yaml`)
- RSS feeds supported for additional platforms
- AI analysis requires API key and model configuration
- Remote storage sync is optional (S3-compatible)
