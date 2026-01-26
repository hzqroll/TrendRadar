# 核心 API 参考

## 目录
- [AppContext](#appcontext)
- [StorageManager](#storagemanager)
- [NotificationDispatcher](#notificationdispatcher)
- [配置加载](#配置加载)

## AppContext

**位置**: `trendradar/context.py`

AppContext 是应用的中央依赖注入容器，封装所有配置相关的操作。

### 初始化

```python
from trendradar.context import AppContext
from trendradar.core import load_config

config = load_config()
ctx = AppContext(config)
```

### 配置访问属性

```python
# 时区
timezone = ctx.timezone  # 默认: "Asia/Shanghai"

# 排名阈值
threshold = ctx.rank_threshold  # 默认: 50

# 权重配置
weights = ctx.weight_config  # {"rank_weight": 0.6, ...}

# 平台列表
platforms = ctx.platforms  # [{"id": "zhihu", "name": "知乎"}, ...]
platform_ids = ctx.platform_ids  # ["zhihu", "weibo", ...]

# RSS 配置
rss_enabled = ctx.rss_enabled
rss_feeds = ctx.rss_feeds

# 显示模式
display_mode = ctx.display_mode  # "keyword" | "platform"
show_new_section = ctx.show_new_section  # bool
region_order = ctx.region_order  # ["hotlist", "rss", "new_items", ...]
```

### 时间操作方法

```python
from datetime import datetime

# 获取当前时间
now: datetime = ctx.get_time()

# 格式化日期文件夹
date_str: str = ctx.format_date()  # "2026-01-22"

# 格式化时间文件名
time_str: str = ctx.format_time()  # "09-30"

# 获取时间显示
time_display: str = ctx.get_time_display()  # "09:30"

# 时间转换
converted = ctx.convert_time_display("09-30")  # "09:30"
```

### 存储操作方法

```python
# 获取存储管理器（延迟初始化，单例）
storage = ctx.get_storage_manager()

# 获取输出路径
output_path = ctx.get_output_path("txt", "09-30.txt")
# → "output/txt/2026-01-22/09-30.txt"
```

### 数据处理方法

```python
# 保存标题
file_path = ctx.save_titles(results, id_to_name, failed_ids)

# 读取当天所有标题
all_results, id_to_name, title_info = ctx.read_today_titles(
    platform_ids=None,  # None=所有平台
    quiet=False
)

# 检测新增标题
new_titles = ctx.detect_new_titles(platform_ids=None, quiet=False)

# 检查是否首次抓取
is_first = ctx.is_first_crawl_today()
```

### 频率词处理方法

```python
# 加载频率词配置
word_groups, filter_words, global_filters = ctx.load_frequency_words(
    frequency_file=None  # None=使用默认路径
)

# 检查标题是否匹配
matches = ctx.matches_word_groups(
    title="华为发布新手机",
    word_groups=word_groups,
    filter_words=filter_words,
    global_filters=global_filters
)
```

### 统计分析方法

```python
# 词频统计
stats, total_titles = ctx.count_frequency(
    results=results,
    word_groups=word_groups,
    filter_words=filter_words,
    id_to_name=id_to_name,
    title_info=title_info,
    new_titles=new_titles,
    mode="daily",  # "daily" | "current" | "incremental"
    global_filters=global_filters,
    quiet=False
)
```

### 报告生成方法

```python
# 准备报告数据
report_data = ctx.prepare_report(
    stats=stats,
    failed_ids=failed_ids,
    new_titles=new_titles,
    id_to_name=id_to_name,
    mode="daily"
)

# 生成 HTML 报告
html_file = ctx.generate_html(
    stats=stats,
    total_titles=total_titles,
    failed_ids=failed_ids,
    new_titles=new_titles,
    id_to_name=id_to_name,
    mode="daily",
    update_info=update_info,
    rss_items=rss_items,
    rss_new_items=rss_new_items,
    ai_analysis=ai_result,
    standalone_data=standalone_data
)

# 渲染 HTML 内容
html_content = ctx.render_html(
    report_data=report_data,
    total_titles=total_titles,
    mode="daily",
    update_info=update_info,
    rss_items=rss_items,
    rss_new_items=rss_new_items,
    ai_analysis=ai_result,
    standalone_data=standalone_data
)
```

### 通知内容渲染方法

```python
# 渲染飞书内容
feishu_content = ctx.render_feishu(
    report_data=report_data,
    update_info=update_info,
    mode="daily"
)

# 渲染钉钉内容
dingtalk_content = ctx.render_dingtalk(
    report_data=report_data,
    update_info=update_info,
    mode="daily"
)

# 分批处理消息内容
batches = ctx.split_content(
    report_data=report_data,
    format_type="feishu",
    update_info=update_info,
    max_bytes=29000,
    mode="daily",
    rss_items=rss_items,
    rss_new_items=rss_new_items,
    ai_content=ai_content,
    standalone_data=standalone_data,
    ai_stats=ai_stats,
    report_type="热点分析报告"
)
```

### 通知发送方法

```python
# 创建通知调度器
dispatcher = ctx.create_notification_dispatcher()

# 创建推送记录管理器
push_manager = ctx.create_push_manager()
```

### 资源清理

```python
# 清理资源（关闭数据库连接等）
ctx.cleanup()
```

## StorageManager

**位置**: `trendradar/storage/manager.py`

存储管理器提供统一的数据持久化接口。

### 获取实例

```python
from trendradar.storage import get_storage_manager

# 单例模式
storage = get_storage_manager(
    backend_type="auto",  # "auto" | "local" | "remote"
    data_dir="output",
    enable_txt=True,
    enable_html=True,
    remote_config={
        "bucket_name": "your-bucket",
        "access_key_id": "your-key",
        "secret_access_key": "your-secret",
        "endpoint_url": "https://your-endpoint.com",
        "region": "auto"
    },
    local_retention_days=30,
    remote_retention_days=90,
    pull_enabled=False,
    pull_days=7,
    timezone="Asia/Shanghai"
)
```

### 数据操作方法

```python
from trendradar.storage import NewsData, RSSData

# 保存新闻数据
success = storage.save_news_data(news_data)

# 保存 RSS 数据
success = storage.save_rss_data(rss_data)

# 获取当天所有数据（daily 模式）
all_data: NewsData = storage.get_today_all_data(date="2026-01-22")

# 获取最新抓取数据（current 模式）
latest_data: NewsData = storage.get_latest_crawl_data(date="2026-01-22")

# 检测新增标题
new_titles = storage.detect_new_titles(current_data)
```

### RSS 操作方法

```python
# 获取 RSS 数据（当日汇总）
rss_data: RSSData = storage.get_rss_data(date="2026-01-22")

# 获取最新 RSS 数据（当前榜单）
latest_rss: RSSData = storage.get_latest_rss_data(date="2026-01-22")

# 检测新增 RSS 条目
new_rss = storage.detect_new_rss_items(current_rss_data)
```

### 报告生成方法

```python
# 保存 TXT 快照
txt_file = storage.save_txt_snapshot(news_data)

# 保存 HTML 报告
html_file = storage.save_html_report(
    html_content="<html>...</html>",
    filename="report.html",
    is_summary=False
)
```

### 推送记录方法

```python
# 检查今天是否已推送
has_pushed = storage.has_pushed_today(date="2026-01-22")

# 记录推送
success = storage.record_push(
    report_type="daily",
    date="2026-01-22"
)
```

### 系统检查方法

```python
# 检查是否首次抓取
is_first = storage.is_first_crawl_today(date="2026-01-22")

# 获取后端名称
backend_name = storage.backend_name  # "local" | "remote"

# 检查是否支持 TXT
supports_txt = storage.supports_txt
```

### 维护方法

```python
# 清理资源
storage.cleanup()

# 清理过期数据
deleted_count = storage.cleanup_old_data(retention_days=30)

# 从远程拉取数据
synced_count = storage.pull_from_remote()
```

## NotificationDispatcher

**位置**: `trendradar/notification/dispatcher.py`

通知调度器负责分发消息到所有配置的渠道。

### 创建实例

```python
from trendradar.notification import NotificationDispatcher

dispatcher = NotificationDispatcher(
    config=config,
    get_time_func=ctx.get_time,
    split_content_func=ctx.split_content,
    translator=translator  # 可选 AITranslator
)
```

### 分发方法

```python
# 分发到所有渠道
results = dispatcher.dispatch_all(
    report_data=report_data,
    report_type="增量分析",
    update_info=update_info,
    proxy_url=proxy_url,
    mode="incremental",
    html_file_path=html_file,
    rss_items=rss_items,
    rss_new_items=rss_new_items,
    ai_analysis=ai_result,
    standalone_data=standalone_data
)

# 结果格式
# {
#   "feishu": True,
#   "dingtalk": False,
#   "telegram": True,
#   ...
# }
```

### RSS 通知方法

```python
# 分发 RSS 通知
results = dispatcher.dispatch_rss(
    rss_items=rss_items,
    feeds_info={"hacker-news": "Hacker News"},
    proxy_url=proxy_url,
    html_file_path=html_file
)
```

## 配置加载

**位置**: `trendradar/core/loader.py`

### load_config

```python
from trendradar.core import load_config

# 加载配置（支持环境变量覆盖）
config = load_config()

# 访问配置
enable_crawler = config["ENABLE_CRAWLER"]
request_interval = config["REQUEST_INTERVAL"]
report_mode = config["REPORT_MODE"]
```

### 配置结构

```python
{
    # 应用配置
    "TIMEZONE": "Asia/Shanghai",
    "ENABLE_CRAWLER": True,
    "ENABLE_NOTIFICATION": True,
    "REQUEST_INTERVAL": 1000,
    "REPORT_MODE": "daily",  # "daily" | "current" | "incremental"

    # 权重配置
    "WEIGHT_CONFIG": {
        "rank_weight": 0.6,
        "frequency_weight": 0.3,
        "hotness_weight": 0.1
    },

    # 平台配置
    "PLATFORMS": [
        {"id": "zhihu", "name": "知乎"},
        {"id": "weibo", "name": "微博"},
        ...
    ],

    # 存储配置
    "STORAGE": {
        "BACKEND": "auto",
        "FORMATS": {"TXT": True, "HTML": True},
        "RETENTION_DAYS": 30,
        ...
    },

    # 通知配置
    "FEISHU_WEBHOOK_URL": "...",
    "DINGTALK_WEBHOOK_URL": "...",
    ...
}
```

## 相关文档

- [存储抽象层详解](../architecture/storage.md)
- [通知系统详解](../architecture/notification.md)
- [系统架构概览](../architecture/overview.md)
