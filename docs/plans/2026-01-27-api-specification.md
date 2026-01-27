# TrendRadar 管理后台 API 详细定义文档

**版本**: v1.0
**创建日期**: 2026-01-27
**作者**: TrendRadar Team
**状态**: 设计阶段

---

## 文档说明

本文档定义 TrendRadar 管理后台系统的所有 RESTful API 接口规范，包括：
- 认证授权 API
- 系统管理 API
- 配置管理 API
- 数据查询 API
- 报告管理 API
- 任务管理 API

**API 基础信息**：
- 基础 URL: `/api`
- 数据格式: JSON
- 字符编码: UTF-8
- 认证方式: JWT Bearer Token

---

## 目录

1. [认证授权 API](#1-认证授权-api)
2. [系统管理 API](#2-系统管理-api)
3. [配置管理 API](#3-配置管理-api)
4. [数据查询 API](#4-数据查询-api)
5. [报告管理 API](#5-报告管理-api)
6. [任务管理 API](#6-任务管理-api)
7. [错误码定义](#7-错误码定义)
8. [数据模型定义](#8-数据模型定义)

---

## 1. 认证授权 API

### 1.1 用户登录

**接口**: `POST /api/auth/login`

**描述**: 用户登录，获取 JWT Token

**请求参数**:
```json
{
  "username": "string",  // 必填，用户名
  "password": "string"   // 必填，密码
}
```

**响应示例** (200 OK):
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",  // Access Token (2小时有效)
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...", // Refresh Token (7天有效)
  "token_type": "bearer",
  "expires_in": 7200,  // 秒数
  "user": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "email": "admin@example.com"
  }
}
```

**错误响应** (400 Bad Request):
```json
{
  "detail": "用户名或密码错误"
}
```

**错误响应** (401 Unauthorized):
```json
{
  "detail": "账号已被禁用"
}
```

---

### 1.2 刷新 Token

**接口**: `POST /api/auth/refresh`

**描述**: 使用 Refresh Token 获取新的 Access Token

**请求参数**:
```json
{
  "refresh_token": "string"  // 必填，Refresh Token
}
```

**响应示例** (200 OK):
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 7200
}
```

**错误响应** (401 Unauthorized):
```json
{
  "detail": "无效的 Refresh Token"
}
```

---

### 1.3 用户登出

**接口**: `POST /api/auth/logout`

**描述**: 用户登出（客户端删除 Token）

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例** (200 OK):
```json
{
  "message": "登出成功"
}
```

---

### 1.4 获取当前用户信息

**接口**: `GET /api/auth/me`

**描述**: 获取当前登录用户信息

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例** (200 OK):
```json
{
  "id": 1,
  "username": "admin",
  "role": "admin",
  "email": "admin@example.com",
  "last_login_at": "2026-01-27T14:30:00",
  "created_at": "2026-01-01T00:00:00"
}
```

**错误响应** (401 Unauthorized):
```json
{
  "detail": "无效的认证凭据"
}
```

---

## 2. 系统管理 API

### 2.1 获取系统状态

**接口**: `GET /api/system/status`

**描述**: 获取系统运行状态和统计信息

**权限**: `viewer` 及以上

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例** (200 OK):
```json
{
  "status": "running",  // running | stopped | error
  "last_crawl": "2026-01-27T14:00:00",
  "next_crawl": "2026-01-27T15:00:00",
  "uptime": 86400,  // 秒数
  "today_stats": {
    "crawl_count": 12,
    "success_count": 11,
    "failure_count": 1,
    "news_count": 1234,
    "match_count": 456,
    "notification_count": 8
  },
  "system_info": {
    "version": "5.3.0",
    "python_version": "3.12.0",
    "hostname": "server-01"
  },
  "recent_errors": [
    {
      "time": "2026-01-27T13:30:00",
      "level": "ERROR",
      "message": "连接超时",
      "source": "crawler"
    }
  ]
}
```

---

### 2.2 手动触发爬虫

**接口**: `POST /api/system/trigger_crawl`

**描述**: 立即执行一次爬虫任务（异步）

**权限**: `operator` 及以上

**请求参数**:
```json
{
  "mode": "daily",  // 可选，daily | current | incremental，默认 daily
  "platforms": ["zhihu", "weibo"],  // 可选，指定平台，空表示全部
  "force": false  // 可选，是否强制执行（忽略时间窗口）
}
```

**响应示例** (202 Accepted):
```json
{
  "task_id": "task_20260127_143000",
  "status": "submitted",
  "message": "任务已提交，正在后台执行",
  "estimated_duration": 120  // 预计执行时长（秒）
}
```

**错误响应** (400 Bad Request):
```json
{
  "detail": "任务已在执行中，请稍后再试"
}
```

---

### 2.3 获取系统日志

**接口**: `GET /api/system/logs`

**描述**: 获取系统运行日志

**权限**: `viewer` 及以上

**查询参数**:
- `level`: 日志级别 (DEBUG|INFO|WARNING|ERROR|ALL)，默认 INFO
- `limit`: 返回条数，默认 50，最大 200
- `offset`: 偏移量，默认 0

**响应示例** (200 OK):
```json
{
  "total": 156,
  "logs": [
    {
      "timestamp": "2026-01-27T14:30:00",
      "level": "INFO",
      "module": "crawler",
      "message": "开始获取知乎热榜数据",
      "extra": {
        "platform": "zhihu"
      }
    },
    {
      "timestamp": "2026-01-27T14:30:05",
      "level": "ERROR",
      "module": "fetcher",
      "message": "请求失败",
      "extra": {
        "error": "Connection timeout",
        "url": "https://newsnow.busiyi.world/api/s?id=zhihu"
      }
    }
  ]
}
```

---

## 3. 配置管理 API

### 3.1 获取所有配置组

**接口**: `GET /api/config/groups`

**描述**: 获取所有配置组及其配置项

**权限**: `viewer` 及以上

**响应示例** (200 OK):
```json
{
  "groups": [
    {
      "id": 1,
      "name": "crawler",
      "label": "爬虫配置",
      "icon": "el-crawler",
      "description": "数据抓取相关配置",
      "order_index": 1,
      "items": [
        {
          "id": 1,
          "key": "crawler.enable",
          "value": "true",
          "value_type": "bool",
          "label": "启用爬虫",
          "description": "是否启用数据抓取功能",
          "default_value": "true",
          "is_required": false,
          "is_secret": false,
          "order_index": 1,
          "updated_at": "2026-01-27T14:00:00"
        },
        {
          "id": 2,
          "key": "crawler.request_interval",
          "value": "1000",
          "value_type": "int",
          "label": "请求间隔（毫秒）",
          "description": "每次请求之间的间隔时间",
          "default_value": "1000",
          "validation_rule": "range:500-60000",
          "is_required": false,
          "is_secret": false,
          "order_index": 2,
          "updated_at": "2026-01-27T14:00:00"
        }
      ]
    },
    {
      "id": 2,
      "name": "notification",
      "label": "通知配置",
      "icon": "el-bell",
      "description": "消息通知相关配置",
      "order_index": 2,
      "items": [
        {
          "id": 10,
          "key": "notification.feishu.webhook_url",
          "value": "******",  // 敏感信息脱敏显示
          "value_type": "string",
          "label": "飞书 Webhook URL",
          "description": "飞书机器人 Webhook 地址",
          "is_secret": true,
          "order_index": 10
        }
      ]
    }
  ]
}
```

---

### 3.2 获取单个配置组

**接口**: `GET /api/config/groups/{group_name}`

**描述**: 获取指定配置组的详细信息

**权限**: `viewer` 及以上

**路径参数**:
- `group_name`: 配置组名称 (crawler|notification|report|storage|ai)

**响应示例**: 同 3.1 返回的单个 group 对象

---

### 3.3 更新配置项

**接口**: `PUT /api/config/items/{item_id}`

**描述**: 更新单个配置项的值

**权限**: `operator` 及以上

**请求参数**:
```json
{
  "value": "string",  // 必填，新的配置值
  "reason": "string"  // 可选，修改原因（用于审计日志）
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "配置已更新，将在下次任务执行时生效",
  "item": {
    "id": 1,
    "key": "crawler.enable",
    "value": "false",
    "updated_at": "2026-01-27T14:30:00"
  }
}
```

**错误响应** (400 Bad Request):
```json
{
  "detail": "配置值验证失败：必须是布尔类型"
}
```

**错误响应** (403 Forbidden):
```json
{
  "detail": "权限不足，无法修改敏感配置"
}
```

---

### 3.4 批量更新配置

**接口**: `POST /api/config/batch_update`

**描述**: 批量更新多个配置项

**权限**: `operator` 及以上

**请求参数**:
```json
{
  "items": [
    {
      "id": 1,
      "value": "false"
    },
    {
      "id": 2,
      "value": "2000"
    }
  ],
  "reason": "string"  // 可选，批量修改原因
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "已更新 2 个配置项",
  "results": [
    {
      "id": 1,
      "success": true
    },
    {
      "id": 2,
      "success": true
    }
  ]
}
```

---

### 3.5 获取配置变更历史

**接口**: `GET /api/config/items/{item_id}/history`

**描述**: 获取配置项的变更历史记录

**权限**: `viewer` 及以上

**查询参数**:
- `limit`: 返回条数，默认 10，最大 50

**响应示例** (200 OK):
```json
{
  "total": 5,
  "history": [
    {
      "id": 1,
      "old_value": "true",
      "new_value": "false",
      "changed_by": "admin",
      "changed_at": "2026-01-27T14:30:00",
      "reason": "临时关闭爬虫"
    },
    {
      "id": 2,
      "old_value": "500",
      "new_value": "1000",
      "changed_by": "admin",
      "changed_at": "2026-01-26T10:00:00",
      "reason": ""
    }
  ]
}
```

---

### 3.6 导出配置

**接口**: `GET /api/config/export`

**描述**: 导出当前所有配置为 YAML 文件

**权限**: `operator` 及以上

**查询参数**:
- `format`: 导出格式 (yaml|json)，默认 yaml

**响应示例** (200 OK):
```yaml
crawler:
  enable: true
  request_interval: 1000
  platforms:
    zhihu:
      id: zhihu
      name: 知乎

notification:
  feishu:
    webhook_url: "******"  # 脱敏显示

report:
  mode: daily
  max_news_per_keyword: 10
```

---

### 3.7 导入配置

**接口**: `POST /api/config/import`

**描述**: 从 YAML 或 JSON 文件导入配置

**权限**: `admin` 仅限

**请求参数**:
```json
{
  "format": "yaml",  // yaml | json
  "content": "string",  // 文件内容
  "overwrite": false  // 是否覆盖现有配置
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "配置导入成功",
  "imported_count": 15,
  "skipped_count": 3,
  "details": [
    {
      "key": "crawler.enable",
      "status": "imported"
    },
    {
      "key": "notification.feishu.webhook_url",
      "status": "skipped",
      "reason": "敏感配置，已跳过"
    }
  ]
}
```

---

## 4. 数据查询 API

### 4.1 查询新闻数据

**接口**: `GET /api/data/news`

**描述**: 查询历史新闻数据，支持分页和多条件筛选

**权限**: `viewer` 及以上

**查询参数**:
- `date`: 日期 (YYYY-MM-DD)，默认今天
- `platform`: 平台 ID (zhihu|weibo|...)，可选
- `keyword`: 关键词搜索，可选
- `page`: 页码，默认 1
- `page_size`: 每页条数，默认 20，最大 100
- `sort_by`: 排序字段 (rank|weight|date)，默认 rank
- `order`: 排序方向 (asc|desc)，默认 desc

**响应示例** (200 OK):
```json
{
  "total": 156,
  "page": 1,
  "page_size": 20,
  "pages": 8,
  "items": [
    {
      "id": 1001,
      "platform": "zhihu",
      "platform_name": "知乎",
      "title": "Python 3.14 发布：性能提升 30%",
      "url": "https://zhihu.com/question/12345",
      "rank": 5,
      "weight": 85.6,
      "first_seen_at": "2026-01-27T08:00:00",
      "last_seen_at": "2026-01-27T14:00:00",
      "seen_count": 3,
      "keyword_matched": "Python"
    },
    {
      "id": 1002,
      "platform": "weibo",
      "platform_name": "微博",
      "title": "AI 技术讨论火热",
      "url": "https://weibo.com/123456",
      "rank": 8,
      "weight": 72.3,
      "first_seen_at": "2026-01-27T09:15:00",
      "last_seen_at": "2026-01-27T13:30:00",
      "seen_count": 2,
      "keyword_matched": "AI"
    }
  ]
}
```

---

### 4.2 获取新闻详情

**接口**: `GET /api/data/news/{news_id}`

**描述**: 获取单条新闻的详细信息

**权限**: `viewer` 及以上

**响应示例** (200 OK):
```json
{
  "id": 1001,
  "platform": "zhihu",
  "platform_name": "知乎",
  "title": "Python 3.14 发布：性能提升 30%",
  "url": "https://zhihu.com/question/12345",
  "rank": 5,
  "weight": 85.6,
  "first_seen_at": "2026-01-27T08:00:00",
  "last_seen_at": "2026-01-27T14:00:00",
  "seen_count": 3,
  "rank_history": [
    {"time": "2026-01-27T08:00:00", "rank": 8},
    {"time": "2026-01-27T10:00:00", "rank": 6},
    {"time": "2026-01-27T12:00:00", "rank": 5},
    {"time": "2026-01-27T14:00:00", "rank": 5}
  ],
  "keyword_matched": "Python",
  "related_news": [
    {
      "id": 1005,
      "title": "Python 3.14 新特性详解",
      "platform": "weibo",
      "similarity": 0.85
    }
  ]
}
```

---

### 4.3 获取趋势数据

**接口**: `GET /api/data/trends`

**描述**: 获取关键词热度趋势数据

**权限**: `viewer` 及以上

**查询参数**:
- `keyword`: 关键词，必填
- `days`: 天数，默认 7，最大 30
- `platform`: 平台筛选，可选

**响应示例** (200 OK):
```json
{
  "keyword": "Python",
  "days": 7,
  "data": [
    {
      "date": "2026-01-21",
      "count": 45,
      "avg_weight": 75.2
    },
    {
      "date": "2026-01-22",
      "count": 52,
      "avg_weight": 78.5
    },
    {
      "date": "2026-01-23",
      "count": 68,
      "avg_weight": 82.1
    }
  ],
  "summary": {
    "total_count": 386,
    "avg_daily_count": 55,
    "peak_date": "2026-01-25",
    "peak_count": 89
  }
}
```

---

### 4.4 关键词统计分析

**接口**: `GET /api/data/keywords/stats`

**描述**: 获取关键词统计信息

**权限**: `viewer` 及以上

**查询参数**:
- `start_date`: 开始日期 (YYYY-MM-DD)
- `end_date`: 结束日期 (YYYY-MM-DD)
- `limit`: 返回条数，默认 20

**响应示例** (200 OK):
```json
{
  "period": {
    "start": "2026-01-20",
    "end": "2026-01-27"
  },
  "keywords": [
    {
      "keyword": "Python",
      "count": 156,
      "avg_weight": 78.5,
      "trend": "up",  // up | down | stable
      "trend_value": 12.5  // 百分比变化
    },
    {
      "keyword": "AI",
      "count": 142,
      "avg_weight": 82.3,
      "trend": "stable",
      "trend_value": 0.8
    }
  ]
}
```

---

### 4.5 平台活跃度对比

**接口**: `GET /api/data/platforms/compare`

**描述**: 对比各平台的数据量和活跃度

**权限**: `viewer` 及以上

**查询参数**:
- `start_date`: 开始日期
- `end_date`: 结束日期

**响应示例** (200 OK):
```json
{
  "period": {
    "start": "2026-01-20",
    "end": "2026-01-27"
  },
  "platforms": [
    {
      "platform": "zhihu",
      "platform_name": "知乎",
      "news_count": 456,
      "avg_weight": 75.8,
      "active_rate": 0.92  // 活跃率
    },
    {
      "platform": "weibo",
      "platform_name": "微博",
      "news_count": 389,
      "avg_weight": 71.2,
      "active_rate": 0.88
    }
  ]
}
```

---

## 5. 报告管理 API

### 5.1 生成报告

**接口**: `POST /api/reports/generate`

**描述**: 生成自定义报告

**权限**: `operator` 及以上

**请求参数**:
```json
{
  "report_type": "daily",  // daily | weekly | custom
  "start_date": "2026-01-20",  // 自定义报告时必填
  "end_date": "2026-01-27",  // 自定义报告时必填
  "include_platforms": ["zhihu", "weibo"],  // 可选
  "include_keywords": ["Python", "AI"],  // 可选
  "format": "html"  // html | pdf | excel
}
```

**响应示例** (202 Accepted):
```json
{
  "report_id": "report_20260127_143000",
  "status": "generating",
  "estimated_time": 10  // 预计生成时长（秒）
}
```

---

### 5.2 查询报告状态

**接口**: `GET /api/reports/{report_id}`

**描述**: 查询报告生成状态

**权限**: `viewer` 及以上

**响应示例** (200 OK):
```json
{
  "report_id": "report_20260127_143000",
  "status": "completed",  // generating | completed | failed
  "progress": 100,
  "file_url": "/reports/2026-01-27/daily_report_20260127.html",
  "file_size": 102400,  // 字节
  "created_at": "2026-01-27T14:30:00",
  "generated_at": "2026-01-27T14:30:10"
}
```

---

### 5.3 下载报告

**接口**: `GET /api/reports/{report_id}/download`

**描述**: 下载已生成的报告文件

**权限**: `viewer` 及以上

**响应**: 文件流（根据格式返回 HTML/PDF/Excel）

---

### 5.4 获取报告列表

**接口**: `GET /api/reports`

**描述**: 获取历史报告列表

**权限**: `viewer` 及以上

**查询参数**:
- `page`: 页码
- `page_size`: 每页条数
- `report_type`: 报告类型筛选
- `start_date`: 开始日期
- `end_date`: 结束日期

**响应示例** (200 OK):
```json
{
  "total": 25,
  "reports": [
    {
      "id": 10,
      "report_id": "report_20260127_143000",
      "report_type": "daily",
      "format": "html",
      "file_size": 102400,
      "created_at": "2026-01-27T14:30:00",
      "created_by": "admin"
    }
  ]
}
```

---

## 6. 任务管理 API

### 6.1 查询任务状态

**接口**: `GET /api/tasks/{task_id}`

**描述**: 查询异步任务执行状态和进度

**权限**: `viewer` 及以上

**响应示例** (200 OK):
```json
{
  "task_id": "task_20260127_143000",
  "state": "PROGRESS",  // PENDING | PROGRESS | SUCCESS | FAILURE
  "progress": 50,
  "status": "分析数据...",
  "result": null,  // 完成后有结果
  "error": null,  // 失败时有错误信息
  "created_at": "2026-01-27T14:30:00",
  "started_at": "2026-01-27T14:30:05",
  "updated_at": "2026-01-27T14:31:00"
}
```

**任务状态**:
- `PENDING`: 等待执行
- `PROGRESS`: 执行中（progress 字段表示进度百分比）
- `SUCCESS`: 执行成功（result 字段包含结果）
- `FAILURE`: 执行失败（error 字段包含错误信息）

---

### 6.2 取消任务

**接口**: `DELETE /api/tasks/{task_id}`

**描述**: 取消正在执行或等待的任务

**权限**: `operator` 及以上

**响应示例** (200 OK):
```json
{
  "task_id": "task_20260127_143000",
  "status": "cancelled",
  "message": "任务已取消"
}
```

**错误响应** (400 Bad Request):
```json
{
  "detail": "任务无法取消（已完成或失败）"
}
```

---

### 6.3 获取任务列表

**接口**: `GET /api/tasks`

**描述**: 获取历史任务列表

**权限**: `viewer` 及以上

**查询参数**:
- `status`: 状态筛选 (pending|progress|success|failure)
- `page`: 页码
- `page_size`: 每页条数

**响应示例** (200 OK):
```json
{
  "total": 50,
  "tasks": [
    {
      "task_id": "task_20260127_143000",
      "type": "crawl",
      "state": "SUCCESS",
      "progress": 100,
      "created_at": "2026-01-27T14:30:00",
      "completed_at": "2026-01-27T14:32:30",
      "duration": 150  // 执行时长（秒）
    }
  ]
}
```

---

### 6.4 获取任务统计

**接口**: `GET /api/tasks/stats`

**描述**: 获取任务统计信息和 Worker 状态

**权限**: `viewer` 及以上

**响应示例** (200 OK):
```json
{
  "workers": {
    "count": 2,
    "status": "running",  // running | stopped
    "workers": [
      {
        "name": "celery@worker1",
        "status": "online",
        "active_tasks": 1,
        "completed_tasks": 156
      },
      {
        "name": "celery@worker2",
        "status": "online",
        "active_tasks": 0,
        "completed_tasks": 142
      }
    ]
  },
  "tasks": {
    "pending": 2,
    "active": 1,
    "succeeded": 298,
    "failed": 3,
    "total": 304
  },
  "queue": {
    "name": "default",
    "length": 2  // 等待队列长度
  }
}
```

---

## 7. 错误码定义

### 7.1 HTTP 状态码

| 状态码 | 说明 |
|-------|------|
| 200 OK | 请求成功 |
| 201 Created | 资源创建成功 |
| 202 Accepted | 请求已接受，正在异步处理 |
| 400 Bad Request | 请求参数错误 |
| 401 Unauthorized | 未认证或认证失败 |
| 403 Forbidden | 权限不足 |
| 404 Not Found | 资源不存在 |
| 409 Conflict | 资源冲突 |
| 422 Unprocessable Entity | 请求格式正确但语义错误 |
| 429 Too Many Requests | 请求频率超限 |
| 500 Internal Server Error | 服务器内部错误 |
| 503 Service Unavailable | 服务暂不可用 |

### 7.2 业务错误码

| 错误码 | 说明 |
|-------|------|
| 1001 | 用户名或密码错误 |
| 1002 | Token 无效或已过期 |
| 1003 | 权限不足 |
| 2001 | 配置项不存在 |
| 2002 | 配置值验证失败 |
| 2003 | 配置导入失败 |
| 3001 | 新闻数据不存在 |
| 3002 | 日期范围无效 |
| 4001 | 任务不存在 |
| 4002 | 任务已取消 |
| 4003 | 任务执行失败 |
| 5001 | 报告生成失败 |
| 5002 | 报告文件不存在 |

### 7.3 错误响应格式

```json
{
  "error_code": 1001,
  "detail": "用户名或密码错误",
  "timestamp": "2026-01-27T14:30:00",
  "request_id": "req_123456"
}
```

---

## 8. 数据模型定义

### 8.1 用户模型 (User)

```typescript
{
  id: number;           // 用户 ID
  username: string;     // 用户名（唯一）
  role: string;         // 角色：admin | operator | viewer
  email?: string;       // 邮箱
  is_active: boolean;   // 是否启用
  last_login_at?: string;  // 最后登录时间 (ISO 8601)
  created_at: string;   // 创建时间 (ISO 8601)
  updated_at: string;   // 更新时间 (ISO 8601)
}
```

### 8.2 配置组模型 (ConfigGroup)

```typescript
{
  id: number;
  name: string;         // 配置组标识
  label: string;        // 显示名称
  icon?: string;        // 图标
  description?: string; // 描述
  order_index: number;  // 排序
  items?: ConfigItem[]; // 配置项列表
  created_at: string;
  updated_at: string;
}
```

### 8.3 配置项模型 (ConfigItem)

```typescript
{
  id: number;
  group_id: number;
  key: string;              // 配置键
  value: string;            // 配置值（字符串形式）
  value_type: string;       // 值类型：string | int | float | bool | json
  label: string;            // 显示标签
  description?: string;     // 详细说明
  default_value?: string;   // 默认值
  validation_rule?: string; // 验证规则
  options?: object;         // 枚举选项
  is_required: boolean;     // 是否必填
  is_secret: boolean;       // 是否敏感信息
  order_index: number;      // 排序
  created_at: string;
  updated_at: string;
}
```

### 8.4 新闻模型 (News)

```typescript
{
  id: number;
  platform: string;         // 平台 ID
  platform_name: string;    // 平台名称
  title: string;            // 标题
  url: string;              // 链接
  rank: number;             // 当前排名
  weight: number;           // 权重分数
  first_seen_at: string;    // 首次出现时间
  last_seen_at: string;     // 最后出现时间
  seen_count: number;       // 出现次数
  keyword_matched?: string; // 匹配的关键词
}
```

### 8.5 任务模型 (Task)

```typescript
{
  task_id: string;          // 任务 ID
  type: string;             // 任务类型：crawl | report | etc
  state: string;            // 状态：PENDING | PROGRESS | SUCCESS | FAILURE
  progress: number;         // 进度 (0-100)
  status?: string;          // 状态描述
  result?: object;          // 结果（成功后）
  error?: string;           // 错误信息（失败后）
  created_at: string;       // 创建时间
  started_at?: string;      // 开始时间
  completed_at?: string;    // 完成时间
  duration?: number;        // 执行时长（秒）
}
```

---

## 9. 通用规范

### 9.1 时间格式

所有时间字段使用 ISO 8601 格式：
```
2026-01-27T14:30:00+08:00
```

### 9.2 分页规范

分页请求参数：
- `page`: 页码，从 1 开始
- `page_size`: 每页条数，默认 20，最大 100

分页响应格式：
```json
{
  "total": 156,      // 总条数
  "page": 1,         // 当前页码
  "page_size": 20,   // 每页条数
  "pages": 8,        // 总页数
  "items": []        // 数据列表
}
```

### 9.3 排序规范

排序参数：
- `sort_by`: 排序字段
- `order`: 排序方向，asc（升序）| desc（降序，默认）

### 9.4 认证规范

除登录接口外，所有 API 需要在请求头中携带 JWT Token：

```
Authorization: Bearer <access_token>
```

### 9.5 限流规范

- 普通用户：60 次/分钟
- 管理员：120 次/分钟
- 登录接口：5 次/分钟

超出限制返回：
```json
{
  "detail": "请求频率超限，请稍后再试"
}
```

---

## 10. WebSocket API

### 10.1 任务进度推送

**接口**: `WS /api/ws/tasks/{task_id}`

**描述**: 实时推送任务执行进度

**消息格式**:
```json
{
  "type": "progress",  // progress | success | failure
  "data": {
    "progress": 50,
    "status": "正在分析数据..."
  }
}
```

### 10.2 配置变更通知

**接口**: `WS /api/ws/config/changes`

**描述**: 实时推送配置变更通知

**消息格式**:
```json
{
  "type": "config_changed",
  "data": {
    "item_id": 1,
    "key": "crawler.enable",
    "old_value": "true",
    "new_value": "false",
    "changed_by": "admin",
    "changed_at": "2026-01-27T14:30:00"
  }
}
```

---

**文档版本**: v1.0
**最后更新**: 2026-01-27
