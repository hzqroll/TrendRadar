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
7. [部署方案](#7-部署方案)
8. [实施计划](#8-实施计划)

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

## 7. 部署方案

### 7.1 开发环境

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

### 7.2 生产部署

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

## 8. 实施计划

### 8.1 开发阶段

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

#### 阶段 6：配置自动重载（1-2周）

- [ ] 配置变更检测
- [ ] 内存缓存机制
- [ ] 自动重载逻辑

### 8.2 测试阶段（2-3周）

- [ ] 单元测试
- [ ] 集成测试
- [ ] E2E 测试
- [ ] 性能测试

### 8.3 部署阶段（1周）

- [ ] Docker 镜像构建
- [ ] 生产环境部署
- [ ] 数据迁移
- [ ] 监控配置

### 8.4 时间估算

总计：**14-20 周**

---

## 附录

### A. 技术选型理由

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

### B. 风险评估

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| 配置加载性能 | 启动时间变长 | Redis 缓存 |
| 数据库依赖 | 单点故障 | 连接池 + 重试机制 |
| 配置冲突 | 多源配置混乱 | 优先级规则 + 冲突检测 |
| 开发复杂度 | 开发周期长 | 分阶段迭代，优先核心功能 |

### C. 后续优化方向

1. **多用户和权限系统**
2. **审计日志系统**
3. **配置审批流程**
4. **更多图表类型**
5. **移动端适配**

---

**文档版本**: v1.0
**最后更新**: 2026-01-26
