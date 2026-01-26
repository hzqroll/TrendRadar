# 通知系统详解

## 目录
- [概述](#概述)
- [架构设计](#架构设计)
- [通知渠道](#通知渠道)
- [消息处理流程](#消息处理流程)
- [多账号支持](#多账号支持)
- [配置方式](#配置方式)
- [使用示例](#使用示例)
- [最佳实践](#最佳实践)
- [故障排查](#故障排查)

## 概述

通知系统是 TrendRadar 的核心功能之一，提供了**灵活的多渠道消息分发能力**。

### 核心特性

- **9+ 内置渠道**：飞书、钉钉、企业微信、Telegram、邮件、ntfy、Bark、Slack、通用 Webhook
- **多账号支持**：所有渠道支持使用 `;` 分隔符配置多个账号
- **智能分批**：自动适配各平台消息大小限制，避免发送失败
- **时间窗口控制**：支持每天只推一次、指定时间段推送
- **消息模板**：各平台特定的消息格式化
- **合并推送**：热榜 + RSS + AI 分析统一推送
- **AI 翻译**：支持多语言翻译推送

## 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────┐
│                   业务逻辑层                         │
│              (NewsAnalyzer, ...)                    │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│          NotificationDispatcher (调度器)             │
│  - 多账号管理                                        │
│  - 内容翻译                                          │
│  - 渠道分发                                          │
└─────────────────────────────────────────────────────┘
                        ↓
        ┌───────────────┼───────────────┐
        ↓               ↓               ↓
┌──────────────┐ ┌──────────┐ ┌─────────────────┐
│ 消息渲染      │ │ 消息分批 │ │ 平台发送器      │
│ (Renderer)   │ │(Splitter)│ │  (Senders)      │
└──────────────┘ └──────────┘ └─────────────────┘
                                            ↓
                    ┌──────────────────────────────┐
                    │      9+ 通知渠道              │
                    │ - Feishu, DingTalk, WeCom    │
                    │ - Telegram, Email, ntfy      │
                    │ - Bark, Slack, Webhook       │
                    └──────────────────────────────┘
```

### 核心组件

#### 1. NotificationDispatcher (`notification/dispatcher.py`)

**职责**：
- 统一的调度入口
- 多账号配置解析和验证
- 内容翻译（可选）
- 渠道分发

**关键方法**：
```python
class NotificationDispatcher:
    def __init__(
        self,
        config: Dict[str, Any],
        get_time_func: Callable,
        split_content_func: Callable,
        translator: Optional[AITranslator] = None,
    ):
        """初始化调度器"""

    def dispatch_all(
        self,
        report_data: Dict,
        report_type: str,
        update_info: Optional[Dict] = None,
        proxy_url: Optional[str] = None,
        mode: str = "daily",
        html_file_path: Optional[str] = None,
        rss_items: Optional[List[Dict]] = None,
        rss_new_items: Optional[List[Dict]] = None,
        ai_analysis: Optional[AIAnalysisResult] = None,
        standalone_data: Optional[Dict] = None,
    ) -> Dict[str, bool]:
        """分发到所有已配置的渠道"""

    def _translate_content(
        self,
        report_data: Dict,
        rss_items: Optional[List[Dict]] = None,
        rss_new_items: Optional[List[Dict]] = None,
    ) -> tuple:
        """翻译推送内容"""
```

#### 2. 消息发送器 (`notification/senders.py`)

每个渠道对应一个发送函数：

```python
# 单账号配置的渠道
send_to_feishu(webhook_url: str, ...)
send_to_dingtalk(webhook_url: str, ...)
send_to_wework(webhook_url: str, ...)
send_to_bark(bark_url: str, ...)
send_to_slack(webhook_url: str, ...)
send_to_generic_webhook(webhook_url: str, ...)

# 多账号配对的渠道
send_to_telegram(bot_token: str, chat_id: str, ...)
send_to_ntfy(server_url: str, topic: str, token: str = "", ...)

# 邮件
send_to_email(
    from_email: str,
    password: str,
    to_email: str,
    ...
)
```

#### 3. 消息分批 (`notification/splitter.py`)

**职责**：
- 根据平台限制将消息分批
- 避免超过平台消息大小限制

**批次大小限制**：
| 平台 | 批次大小（字节） |
|------|----------------|
| 飞书 | 29,000 |
| 钉钉 | 20,000 |
| 企业微信 | 4,000 |
| Telegram | 4,000 |
| ntfy | 3,800 |
| Bark | 3,600 |
| Slack | 4,000 |

#### 4. 消息格式化 (`notification/formatters.py`)

**职责**：
- Markdown 转换为各平台格式
- 特殊字符转义
- 链接格式化

**主要函数**：
```python
def convert_markdown_to_mrkdwn(text: str) -> str:
    """将 Markdown 转换为飞书 mrkdwn 格式"""

def strip_markdown(text: str) -> str:
    """去除 Markdown 格式"""
```

#### 5. 批次管理 (`notification/batch.py`)

**职责**：
- 添加批次头部（第 N/总 批）
- 计算头部占用空间
- 确保消息不超限

**关键函数**：
```python
def add_batch_headers(batches: List[str], channel: str, max_bytes: int) -> List[str]:
    """添加批次头部"""

def get_max_batch_header_size(channel: str) -> int:
    """获取批次头部最大占用空间"""
```

## 通知渠道

### 1. 飞书 (Feishu/Lark)

**特点**：
- 支持富文本卡片消息
- 29KB 消息大小限制
- 支持多账号（`;` 分隔 webhook URL）

**配置**：
```yaml
notification:
  feishu_webhook_url: "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
  # 多账号
  # feishu_webhook_url: "url1;url2;url3"
  feishu_batch_size: 29000
```

**消息格式**：
```json
{
  "msg_type": "text",
  "content": {
    "text": "热点分析报告\n..."
  }
}
```

### 2. 钉钉 (DingTalk)

**特点**：
- Markdown 格式支持
- 20KB 消息大小限制
- 支持多账号

**配置**：
```yaml
notification:
  dingtalk_webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=xxx"
  dingtalk_batch_size: 20000
```

**消息格式**：
```json
{
  "msgtype": "markdown",
  "markdown": {
    "title": "TrendRadar 热点分析报告",
    "text": "### 热点分析报告\n..."
  }
}
```

### 3. 企业微信 (WeCom/WeWork)

**特点**：
- 支持 Markdown 和 Text 两种消息类型
- 4KB 消息大小限制（最小）
- 支持多账号

**配置**：
```yaml
notification:
  wework_webhook_url: "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx"
  wework_msg_type: "markdown"  # markdown | text
  message_batch_size: 4000
```

### 4. Telegram

**特点**：
- 需要配对配置（bot_token + chat_id）
- 支持多账号配对
- 4KB 消息大小限制
- 支持 Markdown 格式

**配置**：
```yaml
notification:
  # 多账号配对（数量必须一致）
  telegram_bot_token: "bot_token1;bot_token2"
  telegram_chat_id: "chat_id1;chat_id2"
```

**消息格式**：
```
https://api.telegram.org/bot{token}/sendMessage
{
  "chat_id": "chat_id",
  "text": "消息内容",
  "parse_mode": "Markdown"
}
```

### 5. 邮件 (Email)

**特点**：
- 自动检测 10+ 邮箱服务商 SMTP 配置
- 支持 HTML 报告附件
- 支持多收件人

**支持的服务商**：
- Gmail, QQ邮箱, Outlook, Hotmail, Live
- 网易（163, 126），新浪，搜狐，天翼
- 阿里云, Yandex, iCloud

**配置**：
```yaml
notification:
  email_from: "your-email@gmail.com"
  email_password: "app-password"
  email_to: "recipient1@example.com;recipient2@example.com"
  # 或自定义 SMTP
  # email_smtp_server: "smtp.your-server.com"
  # email_smtp_port: "587"
```

### 6. ntfy

**特点**：
- 开源推送服务
- 需要配对配置（server_url + topic）
- 可选 token 认证
- 3.8KB 消息大小限制

**配置**：
```yaml
notification:
  ntfy_server_url: "https://ntfy.sh"
  ntfy_topic: "your-topic1;your-topic2"
  ntfy_token: "token1;token2"  # 可选
```

### 7. Bark (iOS)

**特点**：
- iOS 专属推送
- 基于 APNs
- 3.6KB 消息大小限制

**配置**：
```yaml
notification:
  bark_url: "https://api.day.app/your-key;https://api.day.app/your-key2"
  bark_batch_size: 3600
```

### 8. Slack

**特点**：
- 支持 Block Kit 格式
- 4KB 消息大小限制
- 支持多账号

**配置**：
```yaml
notification:
  slack_webhook_url: "https://hooks.slack.com/services/xxx;url2"
  slack_batch_size: 4000
```

### 9. 通用 Webhook

**特点**：
- 支持 Discord, Matrix, IFTTT 等任何 webhook 服务
- 自定义 payload 模板
- 4KB 默认消息大小限制

**配置**：
```yaml
notification:
  generic_webhook_url: "https://your-webhook-url.com/endpoint"
  # 可选：自定义 JSON 模板
  generic_webhook_template: '{"text": "{{content}}", "username": "TrendRadar"}'
```

## 消息处理流程

### 1. 完整流程

```
report_data (原始数据)
    ↓
┌─────────────────────┐
│   翻译（可选）       │
│   - AI 翻译标题     │
│   - 批量翻译        │
└─────────────────────┘
    ↓
┌─────────────────────┐
│   渲染消息内容      │
│   - 平台特定格式    │
│   - 添加区域标签    │
│   - AI 分析内容     │
└─────────────────────┘
    ↓
┌─────────────────────┐
│   消息分批          │
│   - 预留头部空间    │
│   - 智能切分        │
│   - 添加批次序号    │
└─────────────────────┘
    ↓
┌─────────────────────┐
│   逐批发送          │
│   - 格式转换        │
│   - HTTP 请求       │
│   - 错误重试        │
└─────────────────────┘
    ↓
发送结果（成功/失败）
```

### 2. 分批策略

```python
def split_content_into_batches(
    report_data: Dict,
    format_type: str,        # feishu, dingtalk, wework, ...
    max_bytes: int,          # 平台限制
    mode: str,               # daily, current, incremental
    rss_items: Optional[list],
    rss_new_items: Optional[list],
    ai_content: Optional[str],
    standalone_data: Optional[Dict],
    report_type: str,
) -> List[str]:
    """
    分批逻辑：
    1. 预留批次头部空间
    2. 渲染各区域内容（热榜、RSS、AI、独立展示区）
    3. 智能切分（优先在段落边界切分）
    4. 添加批次序号（第 N/总 批）
    """
```

### 3. 区域显示控制

通过 `display.regions` 配置控制各区域显示：

```yaml
display:
  regions:
    hotlist: true          # 热榜区域
    rss: true              # RSS 区域
    new_items: true        # 新增热点区域
    ai_analysis: true      # AI 分析区域
    standalone: false       # 独立展示区
```

## 多账号支持

### 1. 单账号配置（使用 `;` 分隔符）

**飞书、钉钉、企业微信、Bark、Slack、通用 Webhook**：
```yaml
feishu_webhook_url: "url1;url2;url3"
```

### 2. 多账号配对（数量必须一致）

**Telegram**：
```yaml
telegram_bot_token: "token1;token2;token3"
telegram_chat_id: "chat_id1;chat_id2;chat_id3"
```

**ntfy**（token 可选）：
```yaml
ntfy_server_url: "https://ntfy.sh"
ntfy_topic: "topic1;topic2"
ntfy_token: "token1;token2"  # 可选
```

### 3. 账号数量限制

默认每个渠道最多 3 个账号，可通过配置调整：

```yaml
max_accounts_per_channel: 5
```

### 4. 配置验证

系统会自动验证：
- 配对渠道的账号数量是否一致
- 不一致时输出错误并跳过该渠道

**示例**：
```python
# 验证 Telegram 配置
valid, count = validate_paired_configs(
    {"bot_token": tokens, "chat_id": chat_ids},
    "Telegram",
    required_keys=["bot_token", "chat_id"]
)
```

## 配置方式

### 1. YAML 配置文件

```yaml
notification:
  # 全局开关
  enabled: true

  # 推送窗口控制
  push_window:
    enabled: true
    time_range:
      start: "08:00"
      end: "22:00"
    once_per_day: true

  # 消息批次配置
  batch_send_interval: 1.0    # 批次间隔（秒）
  message_batch_size: 4000    # 默认批次大小
  max_accounts_per_channel: 3 # 每渠道最大账号数

  # 各渠道配置
  feishu_webhook_url: "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
  dingtalk_webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=xxx"
  wework_webhook_url: "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx"

  telegram_bot_token: "your-bot-token"
  telegram_chat_id: "your-chat-id"

  ntfy_server_url: "https://ntfy.sh"
  ntfy_topic: "your-topic"

  bark_url: "https://api.day.app/your-key"

  slack_webhook_url: "https://hooks.slack.com/services/xxx"

  generic_webhook_url: "https://your-webhook-url.com/endpoint"

  email_from: "your-email@gmail.com"
  email_password: "app-password"
  email_to: "recipient@example.com"

  # 区域显示控制
  display:
    regions:
      hotlist: true
      rss: true
      new_items: true
      ai_analysis: true
      standalone: false
```

### 2. 环境变量（Docker/GitHub Actions）

```bash
# 通知开关
ENABLE_NOTIFICATION=true

# 推送窗口
PUSH_WINDOW_ENABLED=true
PUSH_WINDOW_START=08:00
PUSH_WINDOW_END=22:00
PUSH_WINDOW_ONCE_PER_DAY=true

# 各渠道配置
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
DINGTALK_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=xxx
WEWORK_WEBHOOK_URL=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# 邮件配置
EMAIL_FROM=your-email@gmail.com
EMAIL_PASSWORD=app-password
EMAIL_TO=recipient@example.com

# 批次配置
BATCH_SEND_INTERVAL=1.0
MESSAGE_BATCH_SIZE=4000
MAX_ACCOUNTS_PER_CHANNEL=3
```

## 使用示例

### 示例 1：基本使用

```python
from trendradar.notification import NotificationDispatcher

# 创建调度器
dispatcher = NotificationDispatcher(
    config=config,
    get_time_func=ctx.get_time,
    split_content_func=ctx.split_content,
)

# 分发到所有渠道
results = dispatcher.dispatch_all(
    report_data=report_data,
    report_type="增量分析",
    update_info=None,
    proxy_url=None,
    mode="incremental",
)

# 检查结果
for channel, success in results.items():
    if success:
        print(f"{channel} 发送成功")
    else:
        print(f"{channel} 发送失败")
```

### 示例 2：通过 AppContext 使用

```python
from trendradar.context import AppContext

ctx = AppContext(config)
dispatcher = ctx.create_notification_dispatcher()

results = dispatcher.dispatch_all(
    report_data=report_data,
    report_type="全天汇总",
    mode="daily",
    rss_items=rss_items,
    rss_new_items=rss_new_items,
    ai_analysis=ai_result,
)
```

### 示例 3：仅发送到指定渠道

```python
# 手动调用发送函数
from trendradar.notification.senders import send_to_feishu

success = send_to_feishu(
    webhook_url="https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
    report_data=report_data,
    report_type="测试报告",
    mode="daily",
    batch_size=29000,
    batch_interval=1.0,
    split_content_func=ctx.split_content,
    get_time_func=ctx.get_time,
)
```

### 示例 4：RSS 通知

```python
# 分发 RSS 通知
results = dispatcher.dispatch_rss(
    rss_items=rss_items,
    feeds_info={"hacker-news": "Hacker News", "36kr": "36氪"},
    proxy_url=None,
    html_file_path=html_file,
)
```

## 最佳实践

### 1. Webhook 安全

**重要提示**：
- ⚠️ **永远不要将 webhook URL 提交到代码仓库**
- ✓ 使用环境变量或 GitHub Secrets
- ✓ Fork 用户：存储在 GitHub Secrets，而非 config.yaml

### 2. 批次大小调优

根据实际内容调整：

```yaml
# 飞书（通常内容较多）
feishu_batch_size: 29000

# 钉钉（适中）
dingtalk_batch_size: 20000

# 企业微信（限制小）
message_batch_size: 4000
```

### 3. 推送时间窗口

避免打扰用户：

```yaml
push_window:
  enabled: true
  time_range:
    start: "08:00"    # 早上8点开始
    end: "22:00"      # 晚上10点结束
  once_per_day: true # 每天只推一次
```

### 4. 多账号负载均衡

```yaml
# 使用 3 个飞书账号分担负载
feishu_webhook_url: "url1;url2;url3"
max_accounts_per_channel: 3
```

### 5. 错误处理

```python
results = dispatcher.dispatch_all(...)

# 检查失败的渠道
failed_channels = [ch for ch, success in results.items() if not success]
if failed_channels:
    print(f"以下渠道发送失败: {', '.join(failed_channels)}")
    # 发送备用通知或记录日志
```

## 故障排查

### 问题 1：飞书/钉钉发送失败

**症状**：
```
飞书第 1/1 批次发送失败，错误：webhook url invalid
```

**原因**：
- Webhook URL 错误或过期
- 机器人被禁用

**解决方法**：
1. 检查 webhook URL 是否正确
2. 重新创建机器人获取新 webhook
3. 检查机器人权限设置

### 问题 2：消息被截断

**症状**：
- 消息显示不完整
- 批次序号显示为 "第 1/2" 但只收到一条

**原因**：
- 批次大小设置过大
- 添加批次头部后超限

**解决方法**：
```yaml
# 减小批次大小
feishu_batch_size: 28000  # 原来是 29000
dingtalk_batch_size: 19000 # 原来是 20000
```

### 问题 3：Telegram 无响应

**症状**：
```
Telegram 发送失败
```

**原因**：
- bot_token 错误
- chat_id 错误
- 机器人未启动

**解决方法**：
```bash
# 测试 bot_token 和 chat_id
curl "https://api.telegram.org/bot{token}/getMe"
curl "https://api.telegram.org/bot{token}/sendMessage?chat_id={chat_id}&text=test"
```

### 问题 4：邮件发送失败

**症状**：
```
邮件发送失败: SMTP authentication error
```

**原因**：
- 密码错误
- 使用了登录密码而非应用专用密码
- SMTP 服务器配置错误

**解决方法**：
1. Gmail：使用应用专用密码（而非登录密码）
2. QQ邮箱：开启 SMTP 服务并使用授权码
3. 检查自定义 SMTP 配置

### 问题 5：多账号配置错误

**症状**：
```
❌ Telegram 配置错误：bot_token 数量(2)与 chat_id 数量(3)不一致
```

**解决方法**：
```yaml
# 确保数量一致
telegram_bot_token: "token1;token2;token3"
telegram_chat_id: "chat_id1;chat_id2;chat_id3"
```

## 相关文档

- [存储抽象层详解](storage.md) - 存储系统架构
- [核心 API 参考](../api/core-apis.md) - AppContext API
- [通知 API 参考](../api/notification-apis.md) - 通知 API 详细说明
- [系统架构概览](overview.md) - 整体架构设计
