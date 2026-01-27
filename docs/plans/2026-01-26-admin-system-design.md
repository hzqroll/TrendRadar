# TrendRadar 后台管理系统 - 产品设计文档

**版本**: v1.0
**创建日期**: 2026-01-26
**作者**: TrendRadar Team
**状态**: 设计阶段

---

## 文档概述

本文档定义 TrendRadar 后台管理系统的产品方案，包括功能需求、架构设计、技术实现和实施计划。

### 项目目标

创建一个全功能的 Web 后台管理系统，提供：
- 📊 系统监控与控制
- 📈 数据查询与分析
- ⚙️ 配置与规则管理
- 📑 报告生成与导出

### 核心原则

1. **解耦设计**：后台系统作为独立包 `trendradar_admin`，与核心代码完全分离
2. **配置中心化**：所有配置存储在 MySQL 数据库，支持动态管理
3. **用户友好**：直观的 Web 界面，支持在线编辑
4. **自动重载**：配置变更自动生效，无需重启服务

---

## 目录

1. [项目概述](#1-项目概述)
2. [架构设计](#2-架构设计)
3. [功能模块设计](#3-功能模块设计)
4. [数据库设计](#4-数据库设计)
5. [API 设计](#5-api-设计)
6. [前端设计](#6-前端设计)
7. [安全设计](#7-安全设计) ⭐ 新增
8. [核心代码集成方案](#8-核心代码集成方案) ⭐ 新增
9. [任务队列与异步处理](#9-任务队列与异步处理) ⭐ 新增
10. [部署方案](#10-部署方案)
11. [实施计划](#11-实施计划)

---

## 1. 项目概述

### 1.1 背景

TrendRadar 当前是一个命令行工具，所有配置通过 YAML 文件管理，缺乏可视化界面。随着功能增加，需要更便捷的管理方式。

### 1.2 目标用户

- **主要用户**：系统管理员、内容运营人员
- **使用场景**：
  - 查看爬虫运行状态
  - 编辑配置和过滤规则
  - 查询和分析历史数据
  - 生成和导出报告

### 1.3 核心功能

#### 1.3.1 基础监控与控制
- 系统状态仪表板
- 手动触发爬虫任务
- 实时日志查看
- 配置文件管理

#### 1.3.2 数据查询与分析
- 新闻浏览与搜索
- 热点趋势图表（ECharts）
- 关键词统计分析
- 历史数据对比

#### 1.3.3 配置与规则管理
- 在线编辑所有配置项
- 关键词过滤规则管理
- 通知渠道配置
- 调度任务设置

#### 1.3.4 报告与导出
- 自定义报告生成
- 数据导出（Excel/CSV/JSON）
- 报告模板管理
- 定时报告发送

---

## 2. 架构设计

### 2.1 总体架构

采用**集成模式**，后台作为独立包集成到 TrendRadar 项目中：

```
TrendRadar/
├── trendradar/              # 核心爬虫包（现有）
│   ├── crawler/
│   ├── notification/
│   ├── storage/
│   └── ...
│
├── trendradar_admin/        # 后台管理包（新增）
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── api/                 # API 路由
│   │   ├── system.py         # 系统管理 API
│   │   ├── config.py         # 配置管理 API
│   │   ├── data.py           # 数据查询 API
│   │   └── report.py         # 报告管理 API
│   ├── services/            # 业务逻辑层
│   │   ├── config_service.py    # 配置服务
│   │   ├── data_service.py     # 数据服务
│   │   ├── cache_service.py    # 缓存服务
│   │   └── task_service.py     # 任务服务
│   ├── models/               # SQLAlchemy 模型
│   │   ├── config.py           # 配置表模型
│   │   └── task.py            # 任务表模型
│   ├── schemas/              # Pydantic Schema
│   │   ├── config.py           # 配置 Schema
│   │   ├── data.py             # 数据 Schema
│   │   └── common.py           # 通用 Schema
│   ├── web/                  # Vue 3 前端
│   │   ├── src/
│   │   │   ├── views/           # 页面视图
│   │   │   ├── components/      # 组件
│   │   │   ├── api/            # API 调用
│   │   │   ├── stores/         # Pinia 状态管理
│   │   │   └── utils/          # 工具函数
│   │   ├── public/            # 静态资源
│   │   ├── package.json
│   │   └── vite.config.js
│   └── requirements.txt       # 后端依赖
│
├── config/
│   ├── config.yaml           # 配置备份（仅用于初始化）
│   └── ...
│
└── admin.py                  # 后台启动脚本
```

### 2.2 技术栈

#### 后端
- **框架**: FastAPI 0.104+
- **ORM**: SQLAlchemy 2.0+ (异步支持)
- **数据库**: MySQL 8.0+ (配置存储) + SQLite (业务数据)
- **缓存**: Redis (可选，配置缓存)
- **数据验证**: Pydantic 2.0+
- **API 文档**: 自动生成 (OpenAPI 3.0)

#### 前端
- **框架**: Vue 3.3+
- **UI 组件库**: Element Plus
- **图表库**: ECharts 5.4+
- **HTTP 客户端**: Axios
- **状态管理**: Pinia
- **构建工具**: Vite 5.0+

#### 通信协议
- RESTful API (JSON)
- WebSocket (实时日志、系统状态)

### 2.3 数据流设计

```
┌────────────┐
│  浏览器    │
└─────┬──────┘
      │ HTTP/WebSocket
┌─────▼────────────────────────────────────────┐
│           FastAPI Backend                 │
│  ┌──────────────┬──────────────┬───────────┐  │
│  │   配置管理    │  数据查询     │  系统监控  │  │
│  │              │              │           │  │
│  │  ┌────────┐  │  ┌────────┐  │  ┌──────┐  │  │
│  │  │Config  │  │  │ Data   │  │  │Task │  │  │
│  │  │Service │  │  │Service │  │  │Service│ │ │
│  │  └───┬────┘  │  └───┬────┘  │  └───┬──┘  │  │
│  └───────┼───────┴──────┼────────┴─────┼──────┘   │
│          │              │              │          │
│  ┌───────▼──────────────▼──────────────▼───────┐  │
│  │         MySQL 配置数据库                   │  │
│  │  - config_groups                         │  │
│  │  - config_items                          │  │
│  └──────────────────────────────────────────┘  │
│                                                  │
│  ┌───────────────────────────────────────────┐  │
│  │         Redis 缓存 (可选)                │  │
│  │  - 配置缓存                                │  │
│  │  - 会话缓存                                │  │
│  └──────────────────────────────────────────┘  │
└───────────────────────────────────────────────┘
                    │ 只读访问
                    ↓ (Python 调用)
┌───────────────────────────────────────────────┐
│         TrendRadar Core Package               │
│  - 通过 import 调用                         │
│  - 不修改核心代码                            │
└───────────────────────────────────────────────┘
```

### 2.4 配置加载机制

#### 双源配置策略

```
优先级: 环境变量 > MySQL 数据库 > YAML 文件

1. 环境变量（最高优先级）
   - 用于 Docker/GitHub Actions 部署
   - 覆盖所有其他配置源

2. MySQL 数据库（主配置源）
   - 后台在线编辑的配置
   - 支持动态更新
   - 自动重载机制

3. config.yaml（备份源）
   - 仅在数据库为空时导入
   - 作为配置备份
   - 用于初始化和迁移
```

#### 配置自动重载流程

```
1. 后台启动
   ↓
2. 从 MySQL 加载配置到内存缓存
   ↓
3. 后台定时任务 (每 30 秒)
   ↓
4. 检查 MySQL 配置更新时间戳
   ↓
5. 检测到变化？
   ├─ 是 → 重新加载配置到缓存
   │       → TrendRadar 读取缓存配置
   └─ 否 → 继续运行
```

---

## 3. 功能模块设计

### 3.1 基础监控与控制

#### 3.1.1 系统仪表板

**功能**:
- 实时系统状态概览
- 爬虫任务状态
- 今日数据统计
- 最近错误日志
- 快速操作入口

**页面**:
```
┌────────────────────────────────────────────┐
│  TrendRadar 系统状态                          │
│                                                  │
│  📊 今日统计                                    │
│  • 抓取成功: 12 次                             │
│  • 新增新闻: 1,234 条                           │
│  • 关键词匹配: 456 条                           │
│  • 通知发送: 8 次                               │
│                                                  │
│  ⚙️ 系统配置                                    │
│  • 运行模式: daily                               │
│  • 爬虫状态: 运行中                             │
│  • 下次执行: 14:00                               │
│                                                  │
│  🚀 快速操作                                    │
│  [手动触发爬虫] [查看日志] [编辑配置]          │
│                                                  │
│  📋 最近日志                                    │
│  [14:00] 抓取成功...                            │
│  [13:30] 错误: 连接超时...                       │
└────────────────────────────────────────────┘
```

#### 3.1.2 手动触发控制

**功能**:
- 立即执行一次爬虫
- 选择执行模式（daily/current/incremental）
- 查看执行进度
- 查看执行结果

**API**:
```python
POST /api/system/trigger_crawl
Request:
{
  "mode": "daily",  # daily | current | incremental
  "platforms": ["zhihu", "weibo"],  # 可选，指定平台
  "force": true  # 强制执行（忽略时间窗口）
}
Response:
{
  "task_id": "task_20260126_140000",
  "status": "running",
  "message": "任务已启动"
}
```

### 3.2 数据查询与分析

#### 3.2.1 新闻浏览

**功能**:
- 分页展示历史新闻
- 按平台、关键词、日期筛选
- 搜索新闻标题
- 查看新闻详情（排名变化、首次出现时间等）

**页面**:
```
┌────────────────────────────────────────────┐
│  新闻查询                                        │
│                                                  │
│  筛选:                                          │
│  [平台 ▼] [日期 ▼] [关键词 ▼] [搜索]              │
│                                                  │
│  📰 新闻列表 (共 1,234 条)                       │
│  ┌────────────────────────────────────────┐   │
│  │ 知乎 - "Python 3.14 发布"               │   │
│  │ 排名: 5 | 首次: 08:00 | 次数: 3      │   │
│  │ [查看详情] [查看趋势]                     │   │
│  ├────────────────────────────────────────┤   │
│  │ 微博 - "AI 技术讨论..."                 │   │
│  │ 排名: 8 | 首次: 09:15 | 次数: 2      │   │
│  │ [查看详情] [查看趋势]                     │   │
│  └────────────────────────────────────────┘   │
│  [加载更多...]                                 │
└────────────────────────────────────────────┘
```

#### 3.2.2 趋势分析

**功能**:
- 关键词热度趋势图（折线图）
- 平台活跃度对比（柱状图）
- 关键词共现分析（网络图）
- 时间段对比分析

**图表组件**:
- `<line-chart>`: 热词趋势
- `<bar-chart>`: 平台对比
- <word-cloud>: 关键词云
- `<pie-chart>`: 来源分布

### 3.3 配置与规则管理

#### 3.3.1 配置编辑界面

**功能**:
- 分组展示所有配置项
- 在线编辑配置值
- 配置验证（格式、范围检查）
- 配置历史和回滚
- 导出/导入配置

**页面结构**:
```
配置管理
├── 爬虫配置
│   ├── 平台列表
│   ├── 抓取频率
│   ├── 代理设置
│   └── 超时设置
├── 报告配置
│   ├── 报告模式
│   ├── 显示模式
│   ├── 排名阈值
│   └── 排序方式
├── 通知配置
│   ├── 飞书
│   ├── 钉钉
│   ├── 企业微信
│   └── ...
├── 关键词配置
│   ├── 词组管理
│   ├── 过滤词
│   ├── 必需词
│   └── 数量限制
└── 存储配置
    ├── 后端选择
    ├── 本地存储
    └── 远程存储
```

#### 3.3.2 关键词规则管理

**功能**:
- 可视化编辑关键词
- 实时测试匹配效果
- 导入/导出规则列表
- 拖拽排序词组

**组件设计**:
```vue
<KeywordManager>
  <KeywordGroup v-for="group in groups" :group="group">
    <template #default>
      <div class="group-header">
        <input v-model="group.name" placeholder="词组名称">
        <button @click="removeGroup">删除</button>
      </div>
      <div class="keywords">
        <KeywordItem
          v-for="keyword in group.keywords"
          :keyword="keyword"
          @update="updateKeyword"
          @remove="removeKeyword"
        />
        <button @click="addKeyword">+添加关键词</button>
      </div>
    </template>
  </KeywordGroup>
  <button @click="addGroup">+新建词组</button>
</KeywordManager>
```

### 3.4 报告与导出

#### 3.4.1 报告生成

**功能**:
- 自定义报告类型
- 选择时间范围
- 选择包含的数据源（热榜、RSS）
- 自定义报告模板
- 一键生成（HTML/PDF/Excel）

**报告类型**:
- 日报摘要
- 周报总结
- 专题分析
- 自定义报告

#### 3.4.2 数据导出

**功能**:
- 导出新闻数据（Excel/CSV/JSON）
- 导出配置文件
- 批量导出历史报告

---

## 4. 数据库设计

### 4.1 MySQL 配置数据库

#### 4.1.1 配置组表

```sql
CREATE TABLE config_groups (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '配置组标识，如：crawler, notification',
    label VARCHAR(100) NOT NULL COMMENT '显示名称，如：爬虫配置',
    icon VARCHAR(50) COMMENT '图标（Element Plus 图标名）',
    description TEXT COMMENT '配置组描述',
    order_index INT DEFAULT 0 COMMENT '排序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_order (order_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置分组';
```

#### 4.1.2 配置项表

```sql
CREATE TABLE config_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    group_id INT NOT NULL COMMENT '所属配置组ID',
    key VARCHAR(100) NOT NULL COMMENT '配置键，如：ENABLE_CRAWLER',
    value TEXT COMMENT '配置值',
    value_type ENUM('string', 'int', 'bool', 'json', 'float') NOT NULL DEFAULT 'string' COMMENT '值类型',
    validation_rule VARCHAR(255) COMMENT '验证规则，如：email, url, range:0-100',
    label VARCHAR(200) NOT NULL COMMENT '显示标签',
    placeholder TEXT COMMENT '输入提示',
    description TEXT COMMENT '详细说明',
    default_value TEXT COMMENT '默认值',
    options JSON COMMENT '选项值（枚举类型）',
    is_required BOOLEAN DEFAULT FALSE COMMENT '是否必填',
    is_secret BOOLEAN DEFAULT FALSE COMMENT '是否敏感信息（脱敏显示）',
    order_index INT DEFAULT 0 COMMENT '排序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (group_id) REFERENCES config_groups(id) ON DELETE CASCADE,
    INDEX idx_group (group_id),
    INDEX idx_key (key),
    UNIQUE KEY uk_group_key (group_id, key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置项';
```

#### 4.1.3 配置变更历史表

```sql
CREATE TABLE config_history (
    id INT PRIMARY KEY AUTO_INCREMENT,
    item_id INT NOT NULL COMMENT '配置项ID',
    old_value TEXT COMMENT '旧值',
    new_value TEXT COMMENT '新值',
    changed_by VARCHAR(100) DEFAULT 'admin' COMMENT '修改人',
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason TEXT COMMENT '修改原因',
    FOREIGN KEY (item_id) REFERENCES config_items(id) ON DELETE CASCADE,
    INDEX idx_item (item_id),
    INDEX idx_changed_at (changed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置变更历史';
```

### 4.2 业务数据库（SQLite - 复用现有）

保留 TrendRadar 现有的 SQLite 数据库结构：
- `news` 表：热榜数据
- `rss` 表：RSS 数据
- `push_records` 表：推送记录

### 4.3 数据访问层设计

#### 配置服务接口

```python
class ConfigService:
    """配置管理服务"""

    async def get_all_groups(self) -> List[ConfigGroup]:
        """获取所有配置组"""

    async def get_items_by_group(self, group_name: str) -> List[ConfigItem]:
        """获取配置组的所有项"""

    async def update_item(self, item_id: int, value: Any) -> bool:
        """更新配置项"""

    async def reload_config(self) -> Dict[str, Any]:
        """重新加载配置到缓存"""

    async def get_config_history(self, item_id: int, limit: int = 10):
        """获取配置变更历史"""
```

---

## 5. API 设计

### 5.1 系统管理 API

#### 5.1.1 获取系统状态

```http
GET /api/system/status
```

**Response**:
```json
{
  "status": "running",
  "last_crawl": "2026-01-26T14:00:00",
  "next_crawl": "2026-01-26T15:00:00",
  "today_stats": {
    "crawl_count": 12,
    "news_count": 1234,
    "match_count": 456,
    "notification_count": 8
  },
  "errors": [
    {
      "time": "13:30:00",
      "level": "ERROR",
      "message": "连接超时"
    }
  ]
}
```

#### 5.1.2 手动触发爬虫

```http
POST /api/system/trigger_crawl
```

**Request**:
```json
{
  "mode": "daily",
  "platforms": ["zhihu", "weibo"],
  "force": true
}
```

**Response**:
```json
{
  "task_id": "task_20260126_140000",
  "status": "running",
  "message": "任务已启动"
}
```

### 5.2 配置管理 API

#### 5.2.1 获取所有配置

```http
GET /api/config/groups
```

**Response**:
```json
[
  {
    "id": 1,
    "name": "crawler",
    "label": "爬虫配置",
    "icon": "el-crawler",
    "items": [
      {
        "id": 1,
        "key": "ENABLE_CRAWLER",
        "value": "true",
        "type": "bool",
        "label": "启用爬虫",
        "description": "是否启用数据抓取"
      }
    ]
  }
]
```

#### 5.2.2 更新配置

```http
PUT /api/config/items/{item_id}
```

**Request**:
```json
{
  "value": "false"
}
```

**Response**:
```json
{
  "success": true,
  "message": "配置已更新，将在下次任务执行时生效"
}
```

### 5.3 数据查询 API

#### 5.3.1 查询新闻

```http
GET /api/data/news?date=2026-01-26&platform=zhihu&keyword=AI
```

**Response**:
```json
{
  "total": 156,
  "page": 1,
  "page_size": 20,
  "items": [...]
}
```

#### 5.3.2 获取趋势数据

```http
GET /api/data/trends?keyword=AI&days=7
```

**Response**:
```json
{
  "keyword": "AI",
  "days": 7,
  "data": [
    {"date": "2026-01-20", "count": 120},
    {"date": "2026-01-21", "count": 145},
    ...
  ]
}
```

---

## 6. 前端设计

### 6.1 页面结构

```
src/
├── views/
│   ├── Dashboard.vue         # 仪表板
│   ├── DataBrowser.vue        # 数据浏览
│   ├── TrendAnalysis.vue     # 趋势分析
│   ├── ConfigManager.vue     # 配置管理
│   ├── KeywordManager.vue    # 关键词管理
│   ├── ReportGenerator.vue   # 报告生成
│   └── SystemLogs.vue         # 系统日志
├── components/
│   ├── charts/              # 图表组件
│   ├── config/               # 配置编辑器
│   └── common/               # 通用组件
└── api/
    ├── system.js             # 系统管理 API
    ├── config.js             # 配置管理 API
    ├── data.js               # 数据查询 API
    └── report.js             # 报告 API
```

### 6.2 UI 设计规范

**颜色主题**：
- 主色：#409EFF (蓝色)
- 成功色：#67C23A (绿色)
- 警告色：#E6A23C (橙色)
- 危险色：#F56C6C (红色)
- 背景色：#F5F7FA (浅灰)

**布局结构**：
```
┌────────────────────────────────────────────┐
│  <Header>                                        │
│  [Logo] [仪表板] [数据] [配置] [报告] [用户]    │
└────────────────────────────────────────────┘
┌────────────────────────────────────────────┤
│  <Sidebar>              <Main Content>          │
│   · 仪表板             (路由视图)              │
│   · 数据浏览                                    │
│   · 趋势分析                                    │
│   · 配置管理                                    │
│   · 报告生成                                    │
│   · 系统日志                                    │
└────────────────────────────────────────────┘
```

### 6.3 组件示例

#### 配置编辑器组件

```vue
<template>
  <el-form :model="configData" label-width="200px">
    <el-form-item label="启用爬虫">
      <el-switch
        v-model="configData.ENABLE_CRAWLER"
        active-text="启用"
        inactive-text="禁用"
      />
    </el-form-item>

    <el-form-item label="请求间隔（毫秒）">
      <el-input-number
        v-model="configData.REQUEST_INTERVAL"
        :min="500"
        :max="60000"
        :step="100"
      />
      <span class="tip">建议值：1000-5000</span>
    </el-form-item>

    <el-form-item>
      <el-button type="primary" @click="saveConfig">
        保存配置
      </el-button>
      <el-button @click="resetConfig">重置</el-button>
    </el-form-item>
  </el-form>
</template>
```

---

## 7. 安全设计 ⭐ 新增

### 7.1 认证与授权机制

#### 7.1.1 JWT Token 认证

**实现方案**：
- 使用 `python-jose` + `passlib` 实现 JWT 认证
- Token 有效期：2 小时（可配置）
- Refresh Token 机制：7 天有效期
- Token 存储位置：HTTP-only Cookie（防 XSS）

**认证流程**：
```
1. 用户登录
   ↓
2. 验证用户名密码
   ↓
3. 生成 JWT Access Token (2小时) + Refresh Token (7天)
   ↓
4. 返回 Token，存储在 HTTP-only Cookie
   ↓
5. 后续请求携带 Token
   ↓
6. 后端验证 Token 签名和有效期
   ↓
7. 允许/拒绝访问
```

**API 设计**：
```python
# 登录接口
POST /api/auth/login
Request:
{
  "username": "admin",
  "password": "password123"
}
Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 7200
}

# 刷新 Token
POST /api/auth/refresh
Request:
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 7200
}

# 登出
POST /api/auth/logout
Response:
{
  "message": "登出成功"
}
```

**实现代码示例**：
```python
# trendradar_admin/api/auth.py
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

router = APIRouter()

# JWT 配置
SECRET_KEY = "your-secret-key-here"  # 生产环境从环境变量读取
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120
REFRESH_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """加密密码"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建 Access Token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    """创建 Refresh Token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前用户（依赖注入）"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        token_type: str = payload.get("type")
        if username is None or token_type != "access":
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return username

@router.post("/login")
async def login(username: str, password: str):
    """用户登录"""
    # TODO: 从数据库验证用户
    # user = await get_user_by_username(username)
    # if not user or not verify_password(password, user.hashed_password):
    #     raise HTTPException(status_code=400, detail="用户名或密码错误")

    # 临时硬编码管理员账号（生产环境删除）
    if username != "admin" or password != "admin123":
        raise HTTPException(status_code=400, detail="用户名或密码错误")

    access_token = create_access_token(data={"sub": username})
    refresh_token = create_refresh_token(data={"sub": username})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.post("/refresh")
async def refresh_token(refresh_token: str):
    """刷新 Access Token"""
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        token_type: str = payload.get("type")
        if username is None or token_type != "refresh":
            raise HTTPException(status_code=401, detail="无效的 Refresh Token")
    except JWTError:
        raise HTTPException(status_code=401, detail="无效的 Refresh Token")

    access_token = create_access_token(data={"sub": username})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }
```

#### 7.1.2 RBAC 权限控制

**角色定义**：
```python
class UserRole(str, Enum):
    """用户角色枚举"""
    ADMIN = "admin"        # 管理员：全部权限
    OPERATOR = "operator"  # 运营人员：只读 + 触发任务
    VIEWER = "viewer"      # 访客：只读
```

**权限装饰器**：
```python
from functools import wraps
from fastapi import HTTPException, status

def require_role(allowed_roles: list[str]):
    """角色权限装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, current_user: str = Depends(get_current_user), **kwargs):
            # TODO: 从数据库获取用户角色
            # user = await get_user_by_username(current_user)
            # if user.role not in allowed_roles:
            #     raise HTTPException(status_code=403, detail="权限不足")

            # 临时硬编码（生产环境删除）
            if current_user != "admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="权限不足"
                )

            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator

# 使用示例
@router.put("/config/items/{item_id}")
@require_role([UserRole.ADMIN, UserRole.OPERATOR])
async def update_config(item_id: int, current_user: str = Depends(get_current_user)):
    """更新配置（需要管理员或运营角色）"""
    pass
```

#### 7.1.3 用户管理数据库表

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    hashed_password VARCHAR(255) NOT NULL COMMENT '加密后的密码',
    role ENUM('admin', 'operator', 'viewer') NOT NULL DEFAULT 'viewer' COMMENT '角色',
    email VARCHAR(100) COMMENT '邮箱',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 默认管理员账号（密码: admin123，使用 bcrypt 加密）
INSERT INTO users (username, hashed_password, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLaEmc0i', 'admin');
```

---

### 7.2 API 安全防护

#### 7.2.1 Rate Limiting（请求频率限制）

**实现方案**：
- 使用 `slowapi` 库实现基于 IP 的 Rate Limiting
- 限制规则：
  - 普通用户：60 次/分钟
  - 管理员：120 次/分钟
  - 登录接口：5 次/分钟（防暴力破解）

**实现代码**：
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/auth/login")
@limiter.limit("5/minute")  # 登录接口严格限制
async def login(request: Request):
    pass

@app.get("/api/data/news")
@limiter.limit("60/minute")  # 普通查询接口
async def get_news(request: Request):
    pass
```

#### 7.2.2 CORS 跨域配置

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://your-domain.com"],  # 生产环境指定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 7.2.3 输入验证与 SQL 注入防护

**自动防护**：
- FastAPI + Pydantic 自动进行类型验证
- SQLAlchemy ORM 自动防 SQL 注入
- 参数化查询（不使用字符串拼接）

**示例**：
```python
from pydantic import BaseModel, Field, validator

class ConfigItemUpdate(BaseModel):
    """配置项更新 Schema"""
    value: str = Field(..., min_length=1, max_length=1000)

    @validator('value')
    def validate_value(cls, v):
        """自定义验证逻辑"""
        # 防止 XSS 攻击
        if "<script>" in v.lower():
            raise ValueError("包含非法字符")
        return v
```

#### 7.2.4 HTTPS 强制跳转（生产环境）

```python
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

app.add_middleware(HTTPSRedirectMiddleware)  # 强制 HTTPS
```

---

### 7.3 敏感数据加密

#### 7.3.1 配置加密存储

**加密字段**：
- Webhook URL（飞书、钉钉、企业微信等）
- API 密钥（AI 模型、存储服务）
- 邮件 SMTP 密码
- Telegram Bot Token

**加密实现**：
```python
from cryptography.fernet import Fernet
import os

# 生成密钥（首次启动时生成并保存）
# ENCRYPTION_KEY = Fernet.generate_key()
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")  # 从环境变量读取
cipher_suite = Fernet(ENCRYPTION_KEY.encode())

def encrypt_secret(plain_text: str) -> str:
    """加密敏感数据"""
    encrypted = cipher_suite.encrypt(plain_text.encode())
    return encrypted.decode()

def decrypt_secret(cipher_text: str) -> str:
    """解密敏感数据"""
    decrypted = cipher_suite.decrypt(cipher_text.encode())
    return decrypted.decode()

# 使用示例
webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
encrypted_webhook = encrypt_secret(webhook_url)
# 存储 encrypted_webhook 到数据库

# 读取时解密
decrypted_webhook = decrypt_secret(encrypted_webhook)
```

#### 7.3.2 前端脱敏显示

```vue
<template>
  <el-input
    v-model="configValue"
    type="password"
    show-password
    placeholder="敏感信息已加密存储"
  />
</template>
```

---

### 7.4 安全审计日志

#### 7.4.1 审计日志表

```sql
CREATE TABLE audit_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id INT COMMENT '用户ID',
    username VARCHAR(50) COMMENT '用户名',
    action VARCHAR(100) NOT NULL COMMENT '操作类型',
    resource VARCHAR(200) COMMENT '操作资源',
    details JSON COMMENT '操作详情',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent TEXT COMMENT '用户代理',
    status ENUM('success', 'failure') NOT NULL COMMENT '操作状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='审计日志表';
```

#### 7.4.2 审计日志中间件

```python
from starlette.middleware.base import BaseHTTPMiddleware
import json

class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        # 记录请求开始
        start_time = time.time()

        # 执行请求
        response = await call_next(request)

        # 记录审计日志
        process_time = time.time() - start_time
        if request.url.path.startswith("/api/") and request.url.path not in ["/api/auth/login"]:
            await self.log_audit(request, response, process_time)

        return response

    async def log_audit(self, request, response, process_time):
        """记录审计日志"""
        # TODO: 实现审计日志记录逻辑
        pass
```

---

### 7.5 安全检查清单

**开发环境**：
- [ ] 默认管理员密码修改
- [ ] 禁用 DEBUG 模式
- [ ] 配置环境变量文件（.env）

**生产环境**：
- [ ] 启用 HTTPS
- [ ] 配置强密码策略
- [ ] 启用 Rate Limiting
- [ ] 配置 CORS 白名单
- [ ] 定期备份数据库
- [ ] 配置防火墙规则
- [ ] 启用日志监控与告警
- [ ] 定期安全更新依赖包

---

## 8. 核心代码集成方案 ⭐ 新增

### 8.1 集成架构设计

#### 8.1.1 集成原则

1. **零侵入原则**：不修改 `trendradar` 核心包代码
2. **依赖注入**：通过 `AppContext` 注入配置
3. **进程隔离**：后台和爬虫可在不同进程中运行
4. **配置共享**：通过 MySQL 数据库共享配置

#### 8.1.2 集成层次架构

```
┌─────────────────────────────────────────────┐
│         TrendRadar Admin Backend           │
│  (FastAPI Web 服务)                         │
│                                              │
│  ┌────────────────────────────────────┐    │
│  │   配置加载层                        │    │
│  │   - MySQL → Dict                   │    │
│  │   - 环境变量覆盖                    │    │
│  │   - 配置验证与缓存                  │    │
│  └──────────────┬─────────────────────┘    │
│                 │                           │
│  ┌──────────────▼─────────────────────┐    │
│  │   核心包集成层 (Integration Layer)  │    │
│  │   - TrendRadarCoreWrapper          │    │
│  │   - 任务管理器                      │    │
│  │   - 结果处理器                      │    │
│  └──────────────┬─────────────────────┘    │
└─────────────────┼───────────────────────────┘
                  │ import 调用
                  ↓
┌─────────────────────────────────────────────┐
│         TrendRadar Core Package            │
│  (trendradar/)                              │
│                                              │
│  - AppContext (配置上下文)                  │
│  - DataFetcher (数据获取)                   │
│  - NewsAnalyzer (新闻分析)                  │
│  - NotificationDispatcher (通知分发)       │
│  - StorageManager (存储管理)                │
└─────────────────────────────────────────────┘
```

---

### 8.2 配置加载与转换

#### 8.2.1 MySQL → Dict 配置转换器

```python
# trendradar_admin/services/config_loader.py
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from trendradar_admin.models.config import ConfigItem

class ConfigLoader:
    """配置加载器：MySQL → YAML 格式字典"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._cache = None

    async def load_config(self, force_reload: bool = False) -> Dict[str, Any]:
        """
        从 MySQL 加载配置并转换为 YAML 格式字典

        Returns:
            Dict[str, Any]: YAML 格式的配置字典
        """
        if self._cache and not force_reload:
            return self._cache

        # 1. 从数据库查询所有配置项
        from sqlalchemy import select
        result = await self.db.execute(select(ConfigItem))
        items = result.scalars().all()

        # 2. 转换为嵌套字典结构
        config = {}
        for item in items:
            # 解析配置键（如：crawler.request_interval）
            keys = item.key.split('.')
            value = self._parse_value(item.value, item.value_type)

            # 构建嵌套字典
            current = config
            for key in keys[:-1]:
                if key not in current:
                    current[key] = {}
                current = current[key]
            current[keys[-1]] = value

        # 3. 应用环境变量覆盖
        config = self._apply_env_overrides(config)

        # 4. 缓存配置
        self._cache = config
        return config

    def _parse_value(self, value: str, value_type: str) -> Any:
        """解析配置值"""
        if value is None:
            return None

        if value_type == 'bool':
            return value.lower() in ('true', '1', 'yes', 'on')
        elif value_type == 'int':
            return int(value)
        elif value_type == 'float':
            return float(value)
        elif value_type == 'json':
            import json
            return json.loads(value)
        else:  # string
            return value

    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """应用环境变量覆盖"""
        import os

        # 环境变量到配置键的映射
        env_mappings = {
            'ENABLE_CRAWLER': 'crawler.enable',
            'REQUEST_INTERVAL': 'crawler.request_interval',
            'REPORT_MODE': 'report.mode',
            'MAX_NEWS_PER_KEYWORD': 'report.max_news_per_keyword',
            'AI_ANALYSIS_ENABLED': 'ai.analysis_enabled',
            'AI_API_KEY': 'ai.api_key',
            'AI_MODEL': 'ai.model',
            'FEISHU_WEBHOOK_URL': 'notification.feishu.webhook_url',
            'TELEGRAM_BOT_TOKEN': 'notification.telegram.bot_token',
            # ... 更多映射
        }

        for env_key, config_key in env_mappings.items():
            env_value = os.getenv(env_key)
            if env_value:
                keys = config_key.split('.')
                current = config
                for key in keys[:-1]:
                    if key not in current:
                        current[key] = {}
                    current = current[key]
                current[keys[-1]] = env_value

        return config

    def clear_cache(self):
        """清除配置缓存"""
        self._cache = None
```

#### 8.2.2 使用示例

```python
# 在后台服务中使用
from trendradar_admin.services.config_loader import ConfigLoader

async def trigger_crawl_task():
    """触发爬虫任务"""
    # 1. 加载配置
    config_loader = ConfigLoader(db_session)
    config_dict = await config_loader.load_config()

    # 2. 创建 AppContext
    from trendradar.context import AppContext
    app_context = AppContext(config_dict)

    # 3. 执行爬虫任务
    # ... (见下文)
```

---

### 8.3 核心包包装器

#### 8.3.1 TrendRadarCoreWrapper

```python
# trendradar_admin/services/core_wrapper.py
from typing import Dict, Any, List
from trendradar.context import AppContext
from trendradar.crawler.fetcher import DataFetcher
from trendradar.core.analyzer import calculate_weights
from trendradar.core.frequency import load_frequency_words, matches_word_groups
from trendradar.notification.dispatcher import NotificationDispatcher
from trendradar.storage.manager import StorageManager
import logging

logger = logging.getLogger(__name__)

class TrendRadarCoreWrapper:
    """TrendRadar 核心包包装器

    提供高级 API 封装核心功能，不修改核心代码
    """

    def __init__(self, config: Dict[str, Any]):
        """
        初始化包装器

        Args:
            config: 配置字典（YAML 格式）
        """
        self.config = config
        self.app_context = AppContext(config)
        self.storage_manager = self.app_context.get_storage_manager()

    async def fetch_data(self, platforms: List[str] = None) -> Dict[str, List[Dict]]:
        """
        获取数据

        Args:
            platforms: 平台列表，None 表示全部平台

        Returns:
            Dict[str, List[Dict]]: {平台名: [新闻列表]}
        """
        fetcher = DataFetcher(self.config)

        if platforms:
            # 指定平台
            all_data = {}
            for platform_id in platforms:
                try:
                    data = await fetcher.fetch_platform(platform_id)
                    all_data[platform_id] = data
                except Exception as e:
                    logger.error(f"获取平台 {platform_id} 数据失败: {e}")
            return all_data
        else:
            # 所有平台
            return await fetcher.fetch_all()

    async def analyze_and_filter(
        self,
        raw_data: Dict[str, List[Dict]],
        mode: str = "daily"
    ) -> Dict[str, Any]:
        """
        分析和过滤数据

        Args:
            raw_data: 原始数据
            mode: 报告模式 (daily/current/incremental)

        Returns:
            Dict[str, Any]: 分析结果
        """
        # 1. 加载关键词规则
        frequency_words = load_frequency_words(self.config)

        # 2. 过滤新闻
        matched_groups = matches_word_groups(raw_data, frequency_words)

        # 3. 计算权重
        for group_name, news_list in matched_groups.items():
            calculate_weights(news_list, self.config)

        # 4. 排序和限制数量
        max_news = self.config.get('report', {}).get('max_news_per_keyword', 10)
        for group_name in matched_groups:
            matched_groups[group_name] = sorted(
                matched_groups[group_name],
                key=lambda x: x.get('weight', 0),
                reverse=True
            )[:max_news]

        return {
            'mode': mode,
            'matched_groups': matched_groups,
            'total_keywords': len(frequency_words),
            'total_news': sum(len(news) for news in matched_groups.values())
        }

    async def send_notifications(
        self,
        analysis_result: Dict[str, Any],
        test_mode: bool = False
    ) -> Dict[str, bool]:
        """
        发送通知

        Args:
            analysis_result: 分析结果
            test_mode: 测试模式（只发送测试通知）

        Returns:
            Dict[str, bool]: {通知渠道: 是否成功}
        """
        dispatcher = NotificationDispatcher(
            self.app_context,
            self.config
        )

        # 生成报告内容
        content = await self._generate_report_content(analysis_result)

        # 发送通知
        results = {}
        if test_mode:
            # 测试模式：只发送第一个渠道
            results['test'] = await dispatcher.send_test_notification(content)
        else:
            # 正常模式：发送所有渠道
            results = await dispatcher.send_all(content)

        return results

    async def save_data(
        self,
        raw_data: Dict[str, List[Dict]],
        analysis_result: Dict[str, Any]
    ) -> List[str]:
        """
        保存数据

        Args:
            raw_data: 原始数据
            analysis_result: 分析结果

        Returns:
            List[str]: 保存的文件路径列表
        """
        saved_paths = []

        # 1. 保存原始数据
        raw_path = await self.storage_manager.save_raw_data(raw_data)
        saved_paths.append(raw_path)

        # 2. 保存报告
        report_path = await self.storage_manager.save_report(analysis_result)
        saved_paths.append(report_path)

        # 3. 同步到远程存储（如果配置）
        if self.config.get('storage', {}).get('remote', {}).get('enabled'):
            await self.storage_manager.sync_to_remote(saved_paths)

        return saved_paths

    async def _generate_report_content(self, analysis_result: Dict[str, Any]) -> str:
        """生成报告内容"""
        # 复用 trendradar.report 的逻辑
        from trendradar.report.generator import generate_report
        return generate_report(analysis_result, self.config)
```

---

### 8.4 任务执行流程

#### 8.4.1 完整执行流程

```python
# trendradar_admin/services/task_service.py
from trendradar_admin.services.core_wrapper import TrendRadarCoreWrapper
from trendradar_admin.services.config_loader import ConfigLoader
import logging

logger = logging.getLogger(__name__)

class TaskService:
    """任务服务"""

    def __init__(self, db_session):
        self.db = db_session

    async def execute_crawl_task(
        self,
        mode: str = "daily",
        platforms: List[str] = None,
        force: bool = False
    ) -> Dict[str, Any]:
        """
        执行爬虫任务

        Args:
            mode: 报告模式
            platforms: 指定平台
            force: 强制执行（忽略时间窗口）

        Returns:
            Dict[str, Any]: 执行结果
        """
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        try:
            logger.info(f"任务 {task_id} 开始执行")

            # 1. 加载配置
            config_loader = ConfigLoader(self.db)
            config_dict = await config_loader.load_config()

            # 2. 创建核心包装器
            core_wrapper = TrendRadarCoreWrapper(config_dict)

            # 3. 获取数据
            logger.info(f"开始获取数据...")
            raw_data = await core_wrapper.fetch_data(platforms)
            logger.info(f"获取到 {len(raw_data)} 个平台的数据")

            # 4. 分析和过滤
            logger.info(f"开始分析数据...")
            analysis_result = await core_wrapper.analyze_and_filter(raw_data, mode)
            logger.info(f"匹配到 {analysis_result['total_news']} 条新闻")

            # 5. 保存数据
            logger.info(f"开始保存数据...")
            saved_paths = await core_wrapper.save_data(raw_data, analysis_result)
            logger.info(f"数据已保存到 {len(saved_paths)} 个文件")

            # 6. 发送通知
            logger.info(f"开始发送通知...")
            notification_results = await core_wrapper.send_notifications(analysis_result)
            logger.info(f"通知发送完成: {notification_results}")

            return {
                'task_id': task_id,
                'status': 'success',
                'raw_data_count': sum(len(data) for data in raw_data.values()),
                'matched_news_count': analysis_result['total_news'],
                'saved_paths': saved_paths,
                'notification_results': notification_results
            }

        except Exception as e:
            logger.error(f"任务 {task_id} 执行失败: {e}", exc_info=True)
            return {
                'task_id': task_id,
                'status': 'failed',
                'error': str(e)
            }
```

#### 8.4.2 API 集成

```python
# trendradar_admin/api/system.py
from fastapi import APIRouter, Depends, BackgroundTasks
from trendradar_admin.services.task_service import TaskService
from trendradar_admin.database import get_db

router = APIRouter()

@router.post("/trigger_crawl")
async def trigger_crawl(
    background_tasks: BackgroundTasks,
    mode: str = "daily",
    platforms: List[str] = None,
    force: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """手动触发爬虫任务"""
    task_service = TaskService(db)

    # 方式1：同步执行（快速任务）
    # result = await task_service.execute_crawl_task(mode, platforms, force)
    # return result

    # 方式2：后台异步执行（推荐，见下一章）
    task_id = await task_service.submit_task(mode, platforms, force)
    return {
        'task_id': task_id,
        'status': 'submitted',
        'message': '任务已提交，正在后台执行'
    }
```

---

### 8.5 配置热重载实现

#### 8.5.1 配置变更检测

```python
# trendradar_admin/services/config_watcher.py
import asyncio
from datetime import datetime
from sqlalchemy import select, func
from trendradar_admin.models.config import ConfigItem

class ConfigWatcher:
    """配置变更监控器"""

    def __init__(self, db: AsyncSession, check_interval: int = 30):
        """
        Args:
            db: 数据库会话
            check_interval: 检查间隔（秒）
        """
        self.db = db
        self.check_interval = check_interval
        self.last_check_time = None
        self._running = False

    async def start(self):
        """启动监控"""
        self._running = True
        self.last_check_time = datetime.now()

        while self._running:
            try:
                await self._check_config_update()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"配置检查失败: {e}")

    async def _check_config_update(self):
        """检查配置更新"""
        # 查询最新更新时间
        result = await self.db.execute(
            select(func.max(ConfigItem.updated_at))
        )
        latest_update = result.scalar()

        if latest_update and latest_update > self.last_check_time:
            logger.info(f"检测到配置更新: {latest_update}")

            # 触发配置重载
            await self._reload_config()

            self.last_check_time = latest_update

    async def _reload_config(self):
        """重新加载配置"""
        # 1. 清除缓存
        config_loader.clear_cache()

        # 2. 重新加载配置
        new_config = await config_loader.load_config(force_reload=True)

        # 3. 通知所有连接的客户端（WebSocket）
        await self._notify_config_update(new_config)

        logger.info("配置已重新加载")

    async def _notify_config_update(self, new_config: Dict[str, Any]):
        """通知配置更新"""
        # TODO: 通过 WebSocket 推送到前端
        pass

    def stop(self):
        """停止监控"""
        self._running = False
```

---

### 8.6 集成测试示例

```python
# tests/test_integration.py
import pytest
from trendradar_admin.services.core_wrapper import TrendRadarCoreWrapper

@pytest.mark.asyncio
async def test_core_wrapper_basic_flow():
    """测试核心包装器基本流程"""
    # 1. 准备测试配置
    config = {
        'crawler': {
            'enable': True,
            'request_interval': 1000,
            'platforms': {'zhihu': {'id': 'zhihu', 'name': '知乎'}}
        },
        'report': {
            'mode': 'current',
            'max_news_per_keyword': 10
        },
        'notification': {
            'enabled': False  # 测试时不发送通知
        },
        'storage': {
            'local': {
                'output_dir': '/tmp/test_output'
            }
        }
    }

    # 2. 创建包装器
    wrapper = TrendRadarCoreWrapper(config)

    # 3. 执行爬取
    raw_data = await wrapper.fetch_data(platforms=['zhihu'])
    assert 'zhihu' in raw_data

    # 4. 分析数据
    analysis_result = await wrapper.analyze_and_filter(raw_data, mode='current')
    assert 'matched_groups' in analysis_result

    # 5. 保存数据
    saved_paths = await wrapper.save_data(raw_data, analysis_result)
    assert len(saved_paths) > 0

    print(f"✅ 集成测试通过: 获取 {len(raw_data['zhihu'])} 条新闻")
```

---

## 9. 任务队列与异步处理 ⭐ 新增

### 9.1 为什么需要任务队列

**问题**：
- 爬虫任务执行时间长（1-5 分钟）
- 同步执行会导致 HTTP 请求超时
- 用户无法实时查看任务进度
- 并发执行多个任务会导致资源竞争

**解决方案**：
- 使用 Celery + Redis 实现任务队列
- 异步执行长时间任务
- 实时反馈任务进度和结果
- 支持任务取消和重试

---

### 9.2 技术栈选择

#### 9.2.1 Celery vs 其他方案

| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|---------|
| **Celery** | 成熟稳定、功能丰富、监控完善 | 依赖重（Redis/RabbitMQ） | 生产环境推荐 |
| **asyncio.Queue** | 轻量级、无额外依赖 | 单机、不支持分布式 | 小规模部署 |
| **RQ (Redis Queue)** | 简单易用 | 功能较少 | 简单任务 |

**推荐方案**：Celery + Redis
- 成熟稳定，社区活跃
- 支持任务优先级、定时任务、任务链
- 提供 Flower 监控工具
- 与 FastAPI 集成良好

---

### 9.3 架构设计

#### 9.3.1 整体架构

```
┌─────────────┐
│   浏览器     │
└──────┬──────┘
       │ HTTP 请求
┌──────▼─────────────────────────────────┐
│         FastAPI Backend                │
│                                          │
│  ┌────────────────────────────────┐    │
│  │   API 接口                      │    │
│  │   POST /api/system/trigger_crawl│  │
│  └────────────┬───────────────────┘    │
│               │                         │
│  ┌────────────▼───────────────────┐    │
│  │   Celery Client                │    │
│  │   - 提交任务到队列              │    │
│  │   - 返回 task_id               │    │
│  └────────────┬───────────────────┘    │
└───────────────┼─────────────────────────┘
                │
                ↓ (Redis 作为消息代理)
┌─────────────────────────────────────────┐
│         Redis + Celery Broker           │
│  - 任务队列                              │
│  - 任务状态存储                          │
│  - 任务结果缓存                          │
└──────────────┬──────────────────────────┘
               │
               ↓ (Worker 执行任务)
┌─────────────────────────────────────────┐
│         Celery Worker                   │
│  (独立进程)                              │
│                                          │
│  ┌────────────────────────────────┐    │
│  │   执行爬虫任务                   │    │
│  │   1. 加载配置                   │    │
│  │   2. 调用核心包装器              │    │
│  │   3. 更新任务进度               │    │
│  │   4. 保存结果                   │    │
│  └────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

---

### 9.4 Celery 配置与实现

#### 9.4.1 安装依赖

```bash
# requirements.txt
celery[redis]==5.3.4
redis==5.0.1
flower==2.0.1  # 可选，Celery 监控工具
```

#### 9.4.2 Celery 应用配置

```python
# trendradar_admin/celery_app.py
from celery import Celery
import os

# Redis 配置
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_DB = os.getenv("REDIS_DB", "0")
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"

# 创建 Celery 应用
celery_app = Celery(
    "trendradar_admin",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=[
        "trendradar_admin.tasks.crawl_tasks",  # 任务模块
    ]
)

# Celery 配置
celery_app.conf.update(
    # 任务结果过期时间（1 天）
    result_expires=86400,

    # 任务执行超时时间（30 分钟）
    task_time_limit=1800,

    # 任务软超时（25 分钟，允许清理）
    task_soft_time_limit=1500,

    # 任务最大重试次数
    task_max_retries=3,

    # 重试倒计时（指数退避）
    task_autoretry_for=(Exception,),
    task_retry_delay=60,

    # 任务序列化方式
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",

    # 时区
    timezone="Asia/Shanghai",
    enable_utc=True,

    # Worker 配置
    worker_prefetch_multiplier=1,  # 每次只预取 1 个任务
    worker_max_tasks_per_child=50,  # 执行 50 个任务后重启 Worker
)
```

#### 9.4.3 定义任务

```python
# trendradar_admin/tasks/crawl_tasks.py
from trendradar_admin.celery_app import celery_app
from trendradar_admin.services.core_wrapper import TrendRadarCoreWrapper
from trendradar_admin.services.config_loader import ConfigLoader
from trendradar_admin.database import get_db_session
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name="tasks.execute_crawl")
def execute_crawl_task(self, mode: str, platforms: list, force: bool, db_url: str):
    """
    执行爬虫任务（Celery 任务）

    Args:
        self: Celery 任务实例
        mode: 报告模式
        platforms: 平台列表
        force: 是否强制执行
        db_url: 数据库连接 URL

    Returns:
        dict: 任务结果
    """
    task_id = self.request.id

    try:
        logger.info(f"任务 {task_id} 开始执行")

        # 更新进度：0%
        self.update_state(state="PROGRESS", meta={"progress": 0, "status": "加载配置..."})

        # 1. 加载配置（需要在新进程中创建数据库连接）
        db = get_db_session(db_url)
        config_loader = ConfigLoader(db)
        config_dict = config_loader.load_config()

        # 更新进度：10%
        self.update_state(state="PROGRESS", meta={"progress": 10, "status": "创建核心包装器..."})

        # 2. 创建核心包装器
        core_wrapper = TrendRadarCoreWrapper(config_dict)

        # 更新进度：20%
        self.update_state(state="PROGRESS", meta={"progress": 20, "status": "获取数据..."})

        # 3. 获取数据
        raw_data = await core_wrapper.fetch_data(platforms)

        # 更新进度：50%
        self.update_state(state="PROGRESS", meta={"progress": 50, "status": "分析数据..."})

        # 4. 分析数据
        analysis_result = await core_wrapper.analyze_and_filter(raw_data, mode)

        # 更新进度：70%
        self.update_state(state="PROGRESS", meta={"progress": 70, "status": "保存数据..."})

        # 5. 保存数据
        saved_paths = await core_wrapper.save_data(raw_data, analysis_result)

        # 更新进度：90%
        self.update_state(state="PROGRESS", meta={"progress": 90, "status": "发送通知..."})

        # 6. 发送通知
        notification_results = await core_wrapper.send_notifications(analysis_result)

        # 完成：100%
        logger.info(f"任务 {task_id} 执行成功")
        return {
            'task_id': task_id,
            'status': 'success',
            'progress': 100,
            'raw_data_count': sum(len(data) for data in raw_data.values()),
            'matched_news_count': analysis_result['total_news'],
            'saved_paths': saved_paths,
            'notification_results': notification_results
        }

    except Exception as e:
        logger.error(f"任务 {task_id} 执行失败: {e}", exc_info=True)

        # 任务失败
        self.update_state(
            state="FAILURE",
            meta={"error": str(e), "progress": 0}
        )

        # 重试任务
        raise self.retry(exc=e, countdown=60)  # 60 秒后重试
```

---

### 9.5 API 集成

#### 9.5.1 提交任务

```python
# trendradar_admin/api/system.py
from fastapi import APIRouter, Depends
from trendradar_admin.tasks.crawl_tasks import execute_crawl_task
from trendradar_admin.database import get_db
import os

router = APIRouter()

@router.post("/trigger_crawl")
async def trigger_crawl(
    mode: str = "daily",
    platforms: list = None,
    force: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """手动触发爬虫任务（异步）"""
    # 提交 Celery 任务
    task = execute_crawl_task.delay(
        mode=mode,
        platforms=platforms,
        force=force,
        db_url=os.getenv("DATABASE_URL")  # 传递数据库 URL
    )

    return {
        'task_id': task.id,
        'status': 'submitted',
        'message': '任务已提交，正在后台执行'
    }
```

#### 9.5.2 查询任务状态

```python
@router.get("/tasks/{task_id}")
async def get_task_status(
    task_id: str,
    current_user: str = Depends(get_current_user)
):
    """查询任务状态"""
    from celery.result import AsyncResult

    task = AsyncResult(task_id, app=celery_app)

    if task.state == 'PENDING':
        response = {
            'task_id': task_id,
            'state': task.state,
            'progress': 0,
            'status': '任务等待中...'
        }
    elif task.state == 'PROGRESS':
        response = {
            'task_id': task_id,
            'state': task.state,
            'progress': task.info.get('progress', 0),
            'status': task.info.get('status', '')
        }
    elif task.state == 'SUCCESS':
        response = {
            'task_id': task_id,
            'state': task.state,
            'progress': 100,
            'result': task.info
        }
    else:  # FAILURE
        response = {
            'task_id': task_id,
            'state': task.state,
            'progress': 0,
            'error': str(task.info)
        }

    return response
```

#### 9.5.3 取消任务

```python
@router.delete("/tasks/{task_id}")
async def cancel_task(
    task_id: str,
    current_user: str = Depends(get_current_user)
):
    """取消任务"""
    from celery.result import AsyncResult

    task = AsyncResult(task_id, app=celery_app)

    if task.state in ['PENDING', 'PROGRESS']:
        task.revoke(terminate=True)  # 终止任务
        return {
            'task_id': task_id,
            'status': 'cancelled',
            'message': '任务已取消'
        }
    else:
        return {
            'task_id': task_id,
            'status': task.state,
            'message': '任务无法取消（已完成或失败）'
        }
```

---

### 9.6 前端实时进度显示

#### 9.6.1 轮询方式

```vue
<!-- TaskProgress.vue -->
<template>
  <div class="task-progress">
    <el-progress
      :percentage="taskProgress"
      :status="taskStatus"
    >
      {{ taskMessage }}
    </el-progress>

    <el-button v-if="taskStatus === 'running'" @click="cancelTask">
      取消任务
    </el-button>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const props = defineProps({
  taskId: String
})

const taskProgress = ref(0)
const taskStatus = ref('pending') // pending | running | success | exception
const taskMessage = ref('')

let pollTimer = null

const fetchTaskStatus = async () => {
  try {
    const response = await axios.get(`/api/system/tasks/${props.taskId}`)
    const data = response.data

    taskProgress.value = data.progress || 0
    taskMessage.value = data.status || ''

    if (data.state === 'PENDING') {
      taskStatus.value = 'pending'
    } else if (data.state === 'PROGRESS') {
      taskStatus.value = 'running'
    } else if (data.state === 'SUCCESS') {
      taskStatus.value = 'success'
      stopPolling()
    } else if (data.state === 'FAILURE') {
      taskStatus.value = 'exception'
      taskMessage.value = data.error
      stopPolling()
    }
  } catch (error) {
    console.error('获取任务状态失败:', error)
  }
}

const startPolling = () => {
  pollTimer = setInterval(fetchTaskStatus, 2000)  // 每 2 秒轮询
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

const cancelTask = async () => {
  try {
    await axios.delete(`/api/system/tasks/${props.taskId}`)
    stopPolling()
    taskMessage.value = '任务已取消'
  } catch (error) {
    console.error('取消任务失败:', error)
  }
}

onMounted(() => {
  startPolling()
})

onUnmounted(() => {
  stopPolling()
})
</script>
```

#### 9.6.2 WebSocket 方式（更优）

```python
# trendradar_admin/api/websocket.py
from fastapi import WebSocket
import asyncio

@router.websocket("/ws/tasks/{task_id}")
async def task_websocket(websocket: WebSocket, task_id: str):
    """任务进度 WebSocket 接口"""
    await websocket.accept()

    try:
        while True:
            # 查询任务状态
            task = AsyncResult(task_id, app=celery_app)

            if task.state == 'SUCCESS':
                await websocket.send_json({
                    'state': 'SUCCESS',
                    'progress': 100,
                    'result': task.result
                })
                break
            elif task.state == 'FAILURE':
                await websocket.send_json({
                    'state': 'FAILURE',
                    'error': str(task.info)
                })
                break
            elif task.state == 'PROGRESS':
                await websocket.send_json({
                    'state': 'PROGRESS',
                    'progress': task.info.get('progress', 0),
                    'status': task.info.get('status', '')
                })

            await asyncio.sleep(1)  # 每 1 秒推送

    except Exception as e:
        await websocket.send_json({
            'state': 'ERROR',
            'error': str(e)
        })
    finally:
        await websocket.close()
```

---

### 9.7 部署 Celery Worker

#### 9.7.1 启动脚本

```bash
#!/bin/bash
# start-celery-worker.sh

# 启动 Celery Worker
celery -A trendradar_admin.celery_app worker \
    --loglevel=info \
    --concurrency=2 \
    --max-tasks-per-child=50 \
    --pidfile=/var/run/celery/%n.pid \
    --logfile=/var/log/celery/%n%I.log
```

#### 9.7.2 Systemd 服务配置

```ini
# /etc/systemd/system/celery.service
[Unit]
Description=Celery Worker for TrendRadar Admin
After=network.target redis.service

[Service]
Type=forking
User=trendradar
Group=trendradar
WorkingDirectory=/opt/trendradar_admin
EnvironmentFile=/opt/trendradar_admin/.env
ExecStart=/opt/trendradar_admin/start-celery-worker.sh
ExecStop=/usr/bin/pkill -9 -f "celery.*worker"
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### 9.7.3 Docker Compose 配置

```yaml
# docker-compose.admin.yml (更新)
version: '3.8'
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  celery-worker:
    build: .
    command: celery -A trendradar_admin.celery_app worker --loglevel=info --concurrency=2
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - DATABASE_URL=mysql+pymysql://root:${MYSQL_ROOT_PASSWORD}@mysql/trendradar_admin
    depends_on:
      - redis
      - mysql
    volumes:
      - ../config:/app/config:ro
      - ../output:/app/output

  flower:  # 可选，Celery 监控工具
    build: .
    command: celery -A trendradar_admin.celery_app flower --port=5555
    ports:
      - "5555:5555"
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      - redis

volumes:
  redis_data:
```

---

### 9.8 监控与调试

#### 9.8.1 Flower 监控工具

```bash
# 启动 Flower
celery -A trendradar_admin.celery_app flower --port=5555

# 访问 http://localhost:5555
# 功能：
# - 查看所有任务
# - 查看任务执行时间
# - 查看 Worker 状态
# - 重试失败任务
```

#### 9.8.2 任务监控 API

```python
@router.get("/tasks/stats")
async def get_task_stats(
    current_user: str = Depends(get_current_user)
):
    """获取任务统计信息"""
    inspect = celery_app.control.inspect()

    stats = {
        'workers': len(inspect.stats() or {}),
        'active_tasks': inspect.active(),
        'scheduled_tasks': inspect.scheduled(),
        'reserved_tasks': inspect.reserved()
    }

    return stats
```

---

### 9.9 任务队列总结

**优势**：
- ✅ 异步执行，不阻塞 HTTP 请求
- ✅ 实时反馈任务进度
- ✅ 支持任务取消和重试
- ✅ 分布式部署，横向扩展
- ✅ 任务优先级和定时任务

**注意事项**：
- ⚠️ 需要 Redis 额外依赖
- ⚠️ 增加系统复杂度
- ⚠️ 需要监控 Worker 状态

---

## 10. 部署方案

### 10.1 开发环境

#### 本地开发

**后端启动**：
```bash
cd trendradar_admin
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**前端启动**：
```bash
cd trendradar_admin/web
npm install
npm run dev
```

#### 数据库初始化

```bash
# 创建 MySQL 数据库
mysql -u root -p -e "CREATE DATABASE trendradar_admin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 导入配置表结构
mysql -u root -p trendradar_admin < database/schema.sql

# 导入初始配置
python -m trendradar_admin.services.init_config
```

### 10.2 生产部署

#### Docker Compose 方案

```yaml
# docker-compose.admin.yml
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: trendradar_admin
    volumes:
      - mysql_data:/var/lib/mysql

  admin:
    build: .
    ports:
      - "8080:8080"
    environment:
      - DB_HOST=mysql
      - DB_PORT=3306
      - DB_USER=root
      - DB_PASSWORD=${MYSQL_ROOT_PASSWORD}
      - DB_NAME=trendradar_admin
    depends_on:
      - mysql
    volumes:
      - ../config:/app/config:ro
      - ../output:/app/output:ro
```

**启动命令**：
```bash
docker-compose -f docker-compose.admin.yml up -d
```

---

## 11. 实施计划

### 11.1 开发阶段

#### 阶段 1：基础框架搭建（2-3周）

- [ ] 搭建 FastAPI 后端框架
- [ ] 搭建 Vue 3 前端框架
- [ ] 设计并创建 MySQL 表结构
- [ ] 实现配置加载机制

#### 阶段 2：配置管理模块（3-4周）

- [ ] 实现配置分组和配置项模型
- [ ] 实现配置 CRUD API
- [ ] 实现配置服务层
- [ ] 前端配置编辑界面
- [ ] 配置验证和测试

#### 阶段 3：系统监控模块（2-3周）

- [ ] 系统状态 API
- [ ] 仪表板前端
- [ ] 手动触发爬虫功能
- [ ] 实时日志查看（WebSocket）

#### 阶段 4：数据查询模块（3-4周）

- [ ] 数据查询 API
- [ ] 新闻浏览界面
- [ ] 搜索和筛选功能
- [ ] 趋势图表（ECharts）

#### 阶段 5：报告生成模块（2-3周）

- [ ] 报告生成 API
- [ ] 报告模板管理
- [ ] 数据导出功能
- [ ] 定时报告发送

#### 阶段 7：安全与权限（2-3周）⭐ 新增

- [ ] 实现 JWT 认证
- [ ] 实现 RBAC 权限控制
- [ ] 配置 Rate Limiting
- [ ] 敏感数据加密
- [ ] 审计日志系统

### 11.2 测试阶段（2-3周）

- [ ] 单元测试
- [ ] 集成测试
- [ ] E2E 测试
- [ ] 性能测试

### 11.3 部署阶段（1周）

- [ ] Docker 镜像构建
- [ ] 生产环境部署
- [ ] 数据迁移
- [ ] 监控配置

### 11.4 时间估算

总计：**16-22 周**（新增安全阶段）

**详细分解**：
- 阶段 1：基础框架（2-3周）
- 阶段 2：配置管理（3-4周）
- 阶段 3：系统监控（2-3周）
- 阶段 4：数据查询（3-4周）
- 阶段 5：报告生成（2-3周）
- 阶段 6：配置重载（1-2周）
- 阶段 7：安全与权限（2-3周）⭐ 新增
- 测试阶段（2-3周）
- 部署阶段（1周）

---

## 附录

### A. 技术选型理由（更新）

**为什么选择 FastAPI？**
- 原生异步支持，性能优秀
- 自动 API 文档
- Python 类型提示
- 与 TrendRadar 技术栈一致

**为什么选择 Vue 3？**
- 学习成本低，中文文档丰富
- Element Plus 组件完善
- 响应式设计良好
- 社区活跃

**为什么选择 MySQL？**
- 成熟稳定
- 支持事务
- 配置变更历史易于实现
- 适合结构化配置数据

**为什么选择 Celery + Redis？** ⭐ 新增
- 成熟稳定的分布式任务队列
- 支持任务优先级、定时任务、重试机制
- 提供完善的监控工具（Flower）
- 与 FastAPI 集成良好

**为什么选择 JWT 认证？** ⭐ 新增
- 无状态，易于扩展
- 支持跨域请求
- 标准化协议，社区支持好
- 适合前后端分离架构

### B. 风险评估（更新）

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| 配置加载性能 | 启动时间变长 | Redis 缓存 + 配置预热 |
| 数据库依赖 | 单点故障 | 连接池 + 重试机制 + 主从复制 |
| 配置冲突 | 多源配置混乱 | 优先级规则 + 冲突检测 |
| 开发复杂度 | 开发周期长 | 分阶段迭代，优先核心功能 |
| **安全漏洞** ⭐ | 数据泄露、未授权访问 | JWT 认证 + RBAC + 审计日志 |
| **任务队列故障** ⭐ | 任务堆积、执行失败 | Redis 高可用 + Worker 监控 + 自动重启 |
| **并发问题** ⭐ | 资源竞争、数据不一致 | Celery 并发控制 + 数据库事务 |

---

### C. 后续优化方向（更新）

1. **多用户和权限系统** ⭐ (已在基础版本实现)
2. **审计日志系统** ⭐ (已在基础版本实现)
3. **配置审批流程**
4. **更多图表类型**
5. **移动端适配**
6. **国际化支持（i18n）**
7. **监控告警系统**
8. **自动备份与恢复**

---

**文档版本**: v2.0 ⭐ （新增安全、集成、任务队列三大模块）
**最后更新**: 2026-01-27
