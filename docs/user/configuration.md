# 配置详解

## 目录
- [配置文件结构](#配置文件结构)
- [应用配置](#应用配置)
- [爬虫配置](#爬虫配置)
- [报告配置](#报告配置)
- [通知配置](#通知配置)
- [存储配置](#存储配置)
- [AI 配置](#ai-配置)
- [环境变量](#环境变量)

## 配置文件结构

```
config/
├── config.yaml              # 主配置文件
└── frequency_words.txt       # 关键词配置
```

## 应用配置

### config.yaml

```yaml
app:
  # 时区设置
  timezone: Asia/Shanghai

  # 版本检查
  version_check_enabled: true
  show_version_update: true

  # 调试模式
  debug: false
```

### 环境变量

```bash
export TIMEZONE="Asia/Shanghai"
export VERSION_CHECK_ENABLED="true"
export DEBUG="false"
```

## 爬虫配置

### config.yaml

```yaml
crawler:
  # 启用/禁用爬虫
  enabled: true

  # 请求间隔（毫秒）
  request_interval: 1000

  # 代理设置
  use_proxy: false
  default_proxy: "http://127.0.0.1:7890"

  # 监控平台列表
  platforms:
    - id: zhihu
      name: 知乎
    - id: weibo
      name: 微博
    - id: toutiao
      name: 今日头条
```

### 环境变量

```bash
export ENABLE_CRAWLER="true"
export REQUEST_INTERVAL="1000"
export USE_PROXY="false"
export DEFAULT_PROXY="http://127.0.0.1:7890"
```

## 报告配置

### config.yaml

```yaml
report:
  # 报告模式
  # - daily: 当日汇总（所有匹配新闻 + 新增区域）
  # - current: 当前榜单（当前排名 + 新增区域）
  # - incremental: 增量模式（仅新增，零重复）
  mode: daily

  # 排名阈值
  rank_threshold: 50

  # 每个关键词最多显示的新闻数
  max_news_per_keyword: 10

  # 排序方式
  sort_by_position_first: false
```

### 显示模式

```yaml
display:
  # 显示模式
  # - keyword: 按关键词分组显示（默认）
  # - platform: 按平台分组显示
  mode: keyword

  # 区域显示控制
  regions:
    hotlist: true          # 热榜区域
    rss: true              # RSS 区域
    new_items: true        # 新增热点区域
    ai_analysis: true      # AI 分析区域
    standalone: false       # 独立展示区

  # 区域显示顺序
  region_order:
    - hotlist
    - rss
    - new_items
    - ai_analysis
    - standalone

  # 独立展示区配置
  standalone:
    platforms: []          # 独立显示的平台ID列表
    rss_feeds: []           # 独立显示的RSS源ID列表
    max_items: 20           # 每个源最多显示条数
```

### 环境变量

```bash
export REPORT_MODE="daily"
export RANK_THRESHOLD="50"
export MAX_NEWS_PER_KEYWORD="10"
export SORT_BY_POSITION_FIRST="false"
export DISPLAY_MODE="keyword"
```

## 通知配置

### config.yaml

```yaml
notification:
  # 启用/禁用通知
  enabled: true

  # 推送窗口控制
  push_window:
    enabled: true
    time_range:
      start: "08:00"
      end: "22:00"
    once_per_day: true

  # 批次配置
  batch_send_interval: 1.0
  message_batch_size: 4000
  max_accounts_per_channel: 3

  # 飞书
  feishu_webhook_url: "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
  feishu_batch_size: 29000
  feishu_message_separator: "---"

  # 钉钉
  dingtalk_webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=xxx"
  dingtalk_batch_size: 20000

  # 企业微信
  wework_webhook_url: "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx"
  wework_msg_type: "markdown"  # markdown | text

  # Telegram（多账号配对）
  telegram_bot_token: "bot_token1;bot_token2"
  telegram_chat_id: "chat_id1;chat_id2"

  # ntfy
  ntfy_server_url: "https://ntfy.sh"
  ntfy_topic: "topic1;topic2"
  ntfy_token: "token1;token2"  # 可选

  # Bark
  bark_url: "https://api.day.app/your-key"
  bark_batch_size: 3600

  # Slack
  slack_webhook_url: "https://hooks.slack.com/services/xxx"
  slack_batch_size: 4000

  # 通用 Webhook
  generic_webhook_url: "https://your-webhook-url.com/endpoint"
  generic_webhook_template: '{"text": "{{content}}"}'

  # 邮件
  email_from: "your-email@gmail.com"
  email_password: "app-password"
  email_to: "recipient1@example.com;recipient2@example.com"
  email_smtp_server: ""  # 自定义 SMTP（可选）
  email_smtp_port: ""
```

### 环境变量

```bash
export ENABLE_NOTIFICATION="true"
export PUSH_WINDOW_ENABLED="true"
export PUSH_WINDOW_START="08:00"
export PUSH_WINDOW_END="22:00"
export PUSH_WINDOW_ONCE_PER_DAY="true"

# 各渠道配置
export FEISHU_WEBHOOK_URL="https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
export DINGTALK_WEBHOOK_URL="https://oapi.dingtalk.com/robot/send?access_token=xxx"
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
```

## 存储配置

### config.yaml

```yaml
storage:
  # 存储后端类型
  # - auto: 自动检测
  # - local: 本地存储
  # - remote: 远程存储
  backend: auto

  # 格式配置
  formats:
    txt: true
    html: true

  # 本地存储
  local:
    data_dir: output
    retention_days: 30  # 0=不删除

  # 远程存储（S3兼容）
  remote:
    bucket_name: your-bucket
    access_key_id: your-access-key
    secret_access_key: your-secret-key
    endpoint_url: https://your-endpoint.com
    region: auto
    retention_days: 90

  # 数据拉取配置
  pull:
    enabled: false
    days: 7
```

### 环境变量

```bash
export STORAGE_BACKEND="auto"
export STORAGE_RETENTION_DAYS="30"
export STORAGE_FORMATS_TXT="true"
export STORAGE_FORMATS_HTML="true"

# 远程存储
export S3_BUCKET_NAME="your-bucket"
export S3_ACCESS_KEY_ID="your-key"
export S3_SECRET_ACCESS_KEY="your-secret"
export S3_ENDPOINT_URL="https://your-endpoint.com"
export S3_REGION="auto"

# 数据拉取
export STORAGE_PULL_ENABLED="false"
export STORAGE_PULL_DAYS="7"
```

## AI 配置

### AI 分析配置

```yaml
ai_analysis:
  # 启用 AI 分析
  enabled: true

  # 分析模式
  # - summary: 摘要模式
  # - detailed: 详细模式
  mode: detailed

  # 最大分析新闻数
  max_news: 20

  # 提示词文件
  prompt_file: config/ai_analysis_prompt.txt
```

### AI 基础配置

```yaml
ai:
  # LiteLLM 模型配置
  # 格式: provider/model
  # 示例: deepseek/deepseek-chat, openai/gpt-4, anthropic/claude-3
  model: deepseek/deepseek-chat

  # API 密钥
  api_key: your-api-key

  # API 基础URL（可选）
  api_base: https://api.deepseek.com/v1

  # 温度参数
  temperature: 0.7

  # 最大 tokens
  max_tokens: 2000
```

### AI 翻译配置

```yaml
ai_translation:
  # 启用翻译
  enabled: true

  # 目标语言
  target_language: English

  # 翻译模型（可选，默认使用 ai.model）
  model: deepseek/deepseek-chat

  # 批量大小
  batch_size: 10
```

### 环境变量

```bash
# AI 分析
export AI_ANALYSIS_ENABLED="true"
export AI_ANALYSIS_MODE="detailed"
export AI_ANALYSIS_MAX_NEWS="20"

# AI 基础
export AI_MODEL="deepseek/deepseek-chat"
export AI_API_KEY="your-api-key"
export AI_API_BASE="https://api.deepseek.com/v1"

# AI 翻译
export AI_TRANSLATION_ENABLED="false"
export AI_TRANSLATION_TARGET_LANGUAGE="English"
```

## RSS 配置

```yaml
rss:
  # 启用 RSS
  enabled: true

  # 请求间隔（毫秒）
  request_interval: 2000

  # 超时时间（秒）
  timeout: 15

  # 代理设置
  use_proxy: false
  proxy_url: ""

  # 新鲜度过滤
  freshness_filter:
    enabled: true
    max_age_days: 3

  # RSS 源列表
  feeds:
    - id: hacker-news
      name: Hacker News
      url: https://news.ycombinator.com/rss
      max_items: 50
      enabled: true
      max_age_days: 3  # 覆盖全局设置

    - id: 36kr
      name: 36氪
      url: https://36kr.com/feed
      max_items: 30
      enabled: true
```

## 权重配置

```yaml
weight:
  # 排名权重
  rank_weight: 0.6

  # 频次权重
  frequency_weight: 0.3

  # 热度权重
  hotness_weight: 0.1
```

## 关键词配置

### frequency_words.txt

```
# 注释行以 # 开头

# 正常词：基本匹配
华为
小米

# 必需词：必须包含（+前缀）
+手机
+芯片

# 过滤词：排除（!前缀）
!广告
!软文

# 数量限制：最多显示条数（@前缀）
@10

# 空行分隔不同的关键词组
# 每组独立统计
```

### 配置示例

```
# 第一组：手机相关
华为
+手机
+芯片
!广告
@10

# 第二组：汽车相关
特斯拉
比亚迪
+电动汽车
@5
```

## 相关文档

- [安装指南](installation.md)
- [使用指南](usage.md)
- [通知系统详解](../architecture/notification.md)
