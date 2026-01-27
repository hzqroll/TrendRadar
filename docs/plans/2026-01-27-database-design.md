# TrendRadar 管理后台数据库设计文档

**版本**: v1.0
**创建日期**: 2026-01-27
**作者**: TrendRadar Team
**状态**: 设计阶段

---

## 文档说明

本文档定义 TrendRadar 管理后台系统的数据库结构，包括：
- MySQL 配置数据库（管理后台专用）
- SQLite 业务数据库（复用 TrendRadar 核心库）

**数据库架构**：
- **MySQL**: 存储配置、用户、审计日志等管理数据
- **SQLite**: 存储新闻数据、推送记录等业务数据

---

## 目录

1. [MySQL 配置数据库](#1-mysql-配置数据库)
2. [SQLite 业务数据库](#2-sqlite-业务数据库)
3. [ER 图](#3-er-图)
4. [索引设计](#4-索引设计)
5. [数据字典](#5-数据字典)
6. [初始化脚本](#6-初始化脚本)

---

## 1. MySQL 配置数据库

### 1.1 数据库信息

- **数据库名**: `trendradar_admin`
- **字符集**: `utf8mb4`
- **排序规则**: `utf8mb4_unicode_ci`
- **存储引擎**: InnoDB
- **时区**: Asia/Shanghai

### 1.2 表结构

#### 1.2.1 用户表 (users)

**用途**: 存储系统用户信息和权限

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名（登录名）',
    hashed_password VARCHAR(255) NOT NULL COMMENT '加密后的密码（bcrypt）',
    role ENUM('admin', 'operator', 'viewer') NOT NULL DEFAULT 'viewer' COMMENT '角色：管理员|运营人员|访客',
    email VARCHAR(100) COMMENT '邮箱地址',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

    INDEX idx_username (username),
    INDEX idx_role (role),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
```

**字段说明**:
- `id`: 主键，自增
- `username`: 登录用户名，唯一
- `hashed_password`: bcrypt 加密后的密码
- `role`: 角色，枚举值
  - `admin`: 管理员，全部权限
  - `operator`: 运营人员，只读 + 触发任务
  - `viewer`: 访客，只读权限
- `email`: 邮箱，可选
- `is_active`: 账号是否启用
- `last_login_at`: 最后登录时间，可为 NULL

**默认数据**:
```sql
INSERT INTO users (username, hashed_password, role, email) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLaEmc0i', 'admin', 'admin@example.com');
-- 默认密码: admin123
```

---

#### 1.2.2 配置组表 (config_groups)

**用途**: 配置项的分组管理

```sql
CREATE TABLE config_groups (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置组ID',
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '配置组标识，如：crawler, notification',
    label VARCHAR(100) NOT NULL COMMENT '显示名称，如：爬虫配置',
    icon VARCHAR(50) COMMENT '图标（Element Plus 图标名）',
    description TEXT COMMENT '配置组描述',
    order_index INT DEFAULT 0 COMMENT '排序（数值越小越靠前）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

    INDEX idx_name (name),
    INDEX idx_order (order_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置分组表';
```

**字段说明**:
- `name`: 配置组唯一标识（如：crawler, notification, report, storage, ai）
- `label`: 前端显示名称
- `icon`: Element Plus 图标名（如：el-crawler, el-bell）
- `order_index`: 排序，用于前端显示顺序

**示例数据**:
```sql
INSERT INTO config_groups (name, label, icon, description, order_index) VALUES
('crawler', '爬虫配置', 'el-crawler', '数据抓取相关配置', 1),
('notification', '通知配置', 'el-bell', '消息通知相关配置', 2),
('report', '报告配置', 'el-document', '报告生成相关配置', 3),
('storage', '存储配置', 'el-folder', '数据存储相关配置', 4),
('ai', 'AI 配置', 'el-magic', 'AI 分析相关配置', 5);
```

---

#### 1.2.3 配置项表 (config_items)

**用途**: 存储具体的配置项

```sql
CREATE TABLE config_items (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置项ID',
    group_id INT NOT NULL COMMENT '所属配置组ID',
    `key` VARCHAR(100) NOT NULL COMMENT '配置键，如：crawler.enable',
    value TEXT COMMENT '配置值（字符串形式）',
    value_type ENUM('string', 'int', 'bool', 'json', 'float') NOT NULL DEFAULT 'string' COMMENT '值类型',
    validation_rule VARCHAR(255) COMMENT '验证规则，如：range:0-100, email, url',
    label VARCHAR(200) NOT NULL COMMENT '显示标签',
    placeholder TEXT COMMENT '输入提示',
    description TEXT COMMENT '详细说明',
    default_value TEXT COMMENT '默认值',
    options JSON COMMENT '选项值（枚举类型）',
    is_required BOOLEAN DEFAULT FALSE COMMENT '是否必填',
    is_secret BOOLEAN DEFAULT FALSE COMMENT '是否敏感信息（脱敏显示）',
    order_index INT DEFAULT 0 COMMENT '排序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

    FOREIGN KEY (group_id) REFERENCES config_groups(id) ON DELETE CASCADE,
    INDEX idx_group (group_id),
    INDEX idx_key (key),
    UNIQUE KEY uk_group_key (group_id, `key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置项表';
```

**字段说明**:
- `group_id`: 所属配置组 ID
- `key`: 配置键，格式如 `crawler.enable`，全局唯一
- `value`: 配置值（统一存储为字符串）
- `value_type`: 值类型，用于前端渲染和后端验证
  - `string`: 字符串
  - `int`: 整数
  - `float`: 浮点数
  - `bool`: 布尔值
  - `json`: JSON 对象/数组
- `validation_rule`: 验证规则
  - `range:min-max`: 数值范围
  - `email`: 邮箱格式
  - `url`: URL 格式
  - 自定义正则表达式
- `is_secret`: 是否敏感信息（如 webhook URL、API 密钥）
- `options`: 枚举类型的可选值（JSON 格式）

**示例数据**:
```sql
-- 爬虫配置
INSERT INTO config_items (group_id, `key`, value, value_type, label, description, default_value, is_required, order_index) VALUES
(1, 'crawler.enable', 'true', 'bool', '启用爬虫', '是否启用数据抓取功能', 'true', FALSE, 1),
(1, 'crawler.request_interval', '1000', 'int', '请求间隔（毫秒）', '每次请求之间的间隔时间', '1000', FALSE, 2);

-- 通知配置
INSERT INTO config_items (group_id, `key`, value, value_type, label, description, default_value, is_secret, order_index) VALUES
(2, 'notification.feishu.webhook_url', '', 'string', '飞书 Webhook URL', '飞书机器人 Webhook 地址', '', TRUE, 10);
```

---

#### 1.2.4 配置变更历史表 (config_history)

**用途**: 记录配置项的变更历史

```sql
CREATE TABLE config_history (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '历史记录ID',
    item_id INT NOT NULL COMMENT '配置项ID',
    old_value TEXT COMMENT '旧值',
    new_value TEXT COMMENT '新值',
    changed_by VARCHAR(100) DEFAULT 'system' COMMENT '修改人用户名',
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '修改时间',
    reason TEXT COMMENT '修改原因',

    FOREIGN KEY (item_id) REFERENCES config_items(id) ON DELETE CASCADE,
    INDEX idx_item (item_id),
    INDEX idx_changed_at (changed_at),
    INDEX idx_changed_by (changed_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置变更历史表';
```

**字段说明**:
- `item_id`: 关联的配置项 ID
- `old_value`: 修改前的值
- `new_value`: 修改后的值
- `changed_by`: 修改人（用户名）
- `reason`: 修改原因（可选）

---

#### 1.2.5 审计日志表 (audit_logs)

**用途**: 记录用户操作审计日志

```sql
CREATE TABLE audit_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    user_id INT COMMENT '用户ID',
    username VARCHAR(50) COMMENT '用户名',
    action VARCHAR(100) NOT NULL COMMENT '操作类型，如：login, update_config, trigger_crawl',
    resource VARCHAR(200) COMMENT '操作资源，如：config.items.1',
    details JSON COMMENT '操作详情（JSON 格式）',
    ip_address VARCHAR(45) COMMENT 'IP地址（IPv4/IPv6）',
    user_agent TEXT COMMENT '用户代理（浏览器信息）',
    status ENUM('success', 'failure') NOT NULL COMMENT '操作状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='审计日志表';
```

**字段说明**:
- `action`: 操作类型
  - `user.login`: 用户登录
  - `user.logout`: 用户登出
  - `config.update`: 更新配置
  - `config.batch_update`: 批量更新配置
  - `system.trigger_crawl`: 触发爬虫
  - `report.generate`: 生成报告
- `resource`: 操作的资源标识
- `details`: 详细信息（JSON 格式）
- `ip_address`: 客户端 IP 地址
- `user_agent`: 客户端 User-Agent
- `status`: 操作结果

---

#### 1.2.6 任务记录表 (task_records)

**用途**: 记录异步任务执行历史

```sql
CREATE TABLE task_records (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '任务记录ID',
    task_id VARCHAR(100) NOT NULL UNIQUE COMMENT 'Celery 任务ID',
    task_type VARCHAR(50) NOT NULL COMMENT '任务类型：crawl|report|sync',
    status ENUM('pending', 'progress', 'success', 'failure', 'cancelled') NOT NULL DEFAULT 'pending' COMMENT '任务状态',
    progress INT DEFAULT 0 COMMENT '进度（0-100）',
    result JSON COMMENT '任务结果（JSON 格式）',
    error_message TEXT COMMENT '错误信息',
    triggered_by VARCHAR(100) COMMENT '触发人',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    started_at TIMESTAMP NULL COMMENT '开始时间',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    duration INT COMMENT '执行时长（秒）',

    INDEX idx_task_id (task_id),
    INDEX idx_status (status),
    INDEX idx_type (task_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='任务记录表';
```

**字段说明**:
- `task_id`: Celery 任务 ID（唯一）
- `task_type`: 任务类型
  - `crawl`: 爬虫任务
  - `report`: 报告生成任务
  - `sync`: 数据同步任务
- `status`: 任务状态
- `progress`: 执行进度（0-100）
- `result`: 任务结果（JSON 格式）
- `error_message`: 错误信息
- `triggered_by`: 触发人（用户名）
- `duration`: 执行时长（秒）

---

## 2. SQLite 业务数据库

### 2.1 数据库信息

- **数据库文件**: `output/trendradar.db`
- **字符集**: UTF-8
- **存储引擎**: SQLite 3
- **用途**: 存储新闻数据和推送记录

### 2.2 表结构

#### 2.2.1 新闻表 (news)

**用途**: 存储热榜新闻数据（复用现有结构）

```sql
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,  -- 平台 ID
    platform_name TEXT NOT NULL,  -- 平台名称
    title TEXT NOT NULL,  -- 标题
    url TEXT NOT NULL,  -- 链接
    rank INTEGER NOT NULL,  -- 排名
    weight REAL DEFAULT 0,  -- 权重分数
    first_seen_at TEXT NOT NULL,  -- 首次出现时间
    last_seen_at TEXT NOT NULL,  -- 最后出现时间
    seen_count INTEGER DEFAULT 1,  -- 出现次数
    news_date TEXT NOT NULL,  -- 新闻日期（YYYY-MM-DD）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_platform (platform),
    INDEX idx_date (news_date),
    INDEX idx_rank (rank),
    INDEX idx_weight (weight)
);
```

---

#### 2.2.2 RSS 表 (rss)

**用途**: 存储 RSS 订阅数据（复用现有结构）

```sql
CREATE TABLE IF NOT EXISTS rss (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,  -- RSS 源
    title TEXT NOT NULL,  -- 标题
    url TEXT NOT NULL,  -- 链接
    published_at TEXT NOT NULL,  -- 发布时间
    description TEXT,  -- 描述
    news_date TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_source (source),
    INDEX idx_date (news_date)
);
```

---

#### 2.2.3 推送记录表 (push_records)

**用途**: 存储通知推送记录（复用现有结构）

```sql
CREATE TABLE IF NOT EXISTS push_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,  -- 通知平台
    status TEXT NOT NULL,  -- 推送状态：success | failure
    message TEXT,  -- 消息内容
    error_message TEXT,  -- 错误信息
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_platform (platform),
    INDEX idx_status (status),
    INDEX idx_sent_at (sent_at)
);
```

---

## 3. ER 图

### 3.1 MySQL 配置数据库 ER 图

```
┌─────────────────────────────────────┐
│            users (用户表)            │
├─────────────────────────────────────┤
│ PK  id                              │
│     username                        │
│     hashed_password                 │
│     role                            │
│     email                           │
│     is_active                       │
│     last_login_at                   │
│     created_at                      │
│     updated_at                      │
└─────────────────────────────────────┘
              │
              │ 触发任务
              ▼
┌─────────────────────────────────────┐
│        task_records (任务表)        │
├─────────────────────────────────────┤
│ PK  id                              │
│     task_id                         │
│     task_type                       │
│     status                          │
│     progress                        │
│     result (JSON)                   │
│     triggered_by ──────────────┐   │
│     created_at                    │   │
└──────────────────────────────────┼─┘
                                   │
                                   │ 产生
                                   ▼
┌─────────────────────────────────────┐
│      audit_logs (审计日志表)       │
├─────────────────────────────────────┤
│ PK  id                              │
│ FK  user_id ────────────────────┐ │
│     username                     │ │
│     action                       │ │
│     resource                     │ │
│     details (JSON)               │ │
│     ip_address                   │ │
│     user_agent                   │ │
│     status                       │ │
│     created_at                   │ │
└──────────────────────────────────┼─┘
                                   │
                                   │ 修改
                                   ▼
┌─────────────────────────────────────┐
│     config_groups (配置组表)       │
├─────────────────────────────────────┤
│ PK  id                              │
│     name                            │
│     label                           │
│     icon                            │
│     description                     │
│     order_index                     │
└─────────────────────────────────────┘
              │ 1
              │
              │ N
              ▼
┌─────────────────────────────────────┐
│     config_items (配置项表)         │
├─────────────────────────────────────┤
│ PK  id                              │
│ FK  group_id ───────────────────┐   │
│     key                            │   │
│     value                          │   │
│     value_type                     │   │
│     label                          │   │
│     description                    │   │
│     is_secret                      │   │
│     order_index                    │   │
└──────────────────────────────────┼─┘
                                   │
                                   │ 1
                                   │
                                   │ N
                                   ▼
┌─────────────────────────────────────┐
│   config_history (配置历史表)       │
├─────────────────────────────────────┤
│ PK  id                              │
│ FK  item_id                         │
│     old_value                       │
│     new_value                       │
│     changed_by                      │
│     changed_at                      │
│     reason                          │
└─────────────────────────────────────┘
```

---

### 3.2 关系说明

**用户相关**:
- `users` 1:N `task_records` - 一个用户可以触发多个任务
- `users` 1:N `audit_logs` - 一个用户可以产生多条审计日志

**配置相关**:
- `config_groups` 1:N `config_items` - 一个配置组包含多个配置项
- `config_items` 1:N `config_history` - 一个配置项有多条变更历史

**审计相关**:
- `task_records` 1:N `audit_logs` - 一个任务产生多条审计日志

---

## 4. 索引设计

### 4.1 MySQL 索引策略

**普通索引**:
- 用户表：`username`, `role`, `email`
- 配置组表：`name`, `order_index`
- 配置项表：`group_id`, `key`
- 审计日志表：`user_id`, `action`, `created_at`, `status`
- 任务记录表：`task_id`, `status`, `task_type`, `created_at`

**唯一索引**:
- 用户表：`username`
- 配置组表：`name`
- 配置项表：`(group_id, key)` 联合唯一索引
- 任务记录表：`task_id`

**外键索引**:
- 所有外键字段自动创建索引

### 4.2 索引优化建议

1. **查询优化**：
   - 按日期范围查询：`created_at` 索引
   - 按状态筛选：`status` 索引
   - 按用户查询：`user_id` 或 `username` 索引

2. **覆盖索引**：
   - 审计日志表：`(user_id, created_at)` 联合索引
   - 任务记录表：`(status, created_at)` 联合索引

3. **索引维护**：
   - 定期分析慢查询
   - 使用 `EXPLAIN` 分析查询计划
   - 避免过多索引影响写入性能

---

## 5. 数据字典

### 5.1 枚举值定义

#### 5.1.1 用户角色 (users.role)

| 值 | 说明 | 权限 |
|----|------|------|
| `admin` | 管理员 | 全部权限 |
| `operator` | 运营人员 | 只读 + 触发任务 + 更新配置 |
| `viewer` | 访客 | 只读权限 |

#### 5.1.2 配置值类型 (config_items.value_type)

| 值 | 说明 | 前端控件 | 示例 |
|----|------|---------|------|
| `string` | 字符串 | Input | `"https://example.com"` |
| `int` | 整数 | InputNumber | `1000` |
| `float` | 浮点数 | InputNumber | `0.85` |
| `bool` | 布尔值 | Switch | `true` |
| `json` | JSON 对象 | JSON Editor | `{"key": "value"}` |

#### 5.1.3 任务状态 (task_records.status)

| 值 | 说明 |
|----|------|
| `pending` | 等待执行 |
| `progress` | 执行中 |
| `success` | 执行成功 |
| `failure` | 执行失败 |
| `cancelled` | 已取消 |

#### 5.1.4 审计日志状态 (audit_logs.status)

| 值 | 说明 |
|----|------|
| `success` | 操作成功 |
| `failure` | 操作失败 |

---

## 6. 初始化脚本

### 6.1 数据库创建脚本

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS trendradar_admin
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE trendradar_admin;
```

### 6.2 表创建脚本

```sql
-- 1. 创建用户表
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'operator', 'viewer') NOT NULL DEFAULT 'viewer',
    email VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    last_login_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 创建配置组表
CREATE TABLE config_groups (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    label VARCHAR(100) NOT NULL,
    icon VARCHAR(50),
    description TEXT,
    order_index INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_name (name),
    INDEX idx_order (order_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. 创建配置项表
CREATE TABLE config_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    group_id INT NOT NULL,
    `key` VARCHAR(100) NOT NULL,
    value TEXT,
    value_type ENUM('string', 'int', 'bool', 'json', 'float') NOT NULL DEFAULT 'string',
    validation_rule VARCHAR(255),
    label VARCHAR(200) NOT NULL,
    placeholder TEXT,
    description TEXT,
    default_value TEXT,
    options JSON,
    is_required BOOLEAN DEFAULT FALSE,
    is_secret BOOLEAN DEFAULT FALSE,
    order_index INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (group_id) REFERENCES config_groups(id) ON DELETE CASCADE,
    INDEX idx_group (group_id),
    INDEX idx_key (key),
    UNIQUE KEY uk_group_key (group_id, `key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. 创建配置历史表
CREATE TABLE config_history (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    item_id INT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    changed_by VARCHAR(100) DEFAULT 'system',
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason TEXT,

    FOREIGN KEY (item_id) REFERENCES config_items(id) ON DELETE CASCADE,
    INDEX idx_item (item_id),
    INDEX idx_changed_at (changed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. 创建审计日志表
CREATE TABLE audit_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    username VARCHAR(50),
    action VARCHAR(100) NOT NULL,
    resource VARCHAR(200),
    details JSON,
    ip_address VARCHAR(45),
    user_agent TEXT,
    status ENUM('success', 'failure') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. 创建任务记录表
CREATE TABLE task_records (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    task_id VARCHAR(100) NOT NULL UNIQUE,
    task_type VARCHAR(50) NOT NULL,
    status ENUM('pending', 'progress', 'success', 'failure', 'cancelled') NOT NULL DEFAULT 'pending',
    progress INT DEFAULT 0,
    result JSON,
    error_message TEXT,
    triggered_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    duration INT,

    INDEX idx_task_id (task_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 6.3 初始数据导入

```sql
-- 1. 导入默认管理员账号
INSERT INTO users (username, hashed_password, role, email) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLaEmc0i', 'admin', 'admin@example.com');

-- 2. 导入配置组
INSERT INTO config_groups (name, label, icon, description, order_index) VALUES
('crawler', '爬虫配置', 'el-crawler', '数据抓取相关配置', 1),
('notification', '通知配置', 'el-bell', '消息通知相关配置', 2),
('report', '报告配置', 'el-document', '报告生成相关配置', 3),
('storage', '存储配置', 'el-folder', '数据存储相关配置', 4),
('ai', 'AI 配置', 'el-magic', 'AI 分析相关配置', 5);

-- 3. 导入配置项（示例）
-- 爬虫配置
INSERT INTO config_items (group_id, `key`, value, value_type, label, description, default_value, order_index) VALUES
(1, 'crawler.enable', 'true', 'bool', '启用爬虫', '是否启用数据抓取功能', 'true', 1),
(1, 'crawler.request_interval', '1000', 'int', '请求间隔（毫秒）', '每次请求之间的间隔时间', '1000', 2),
(1, 'crawler.timeout', '10', 'int', '请求超时（秒）', 'HTTP 请求超时时间', '10', 3);

-- 报告配置
INSERT INTO config_items (group_id, `key`, value, value_type, label, description, default_value, order_index) VALUES
(3, 'report.mode', 'daily', 'string', '报告模式', '报告生成模式', 'daily', 1),
(3, 'report.max_news_per_keyword', '10', 'int', '最大新闻数', '每个关键词最多显示的新闻数量', '10', 2);

-- 通知配置
INSERT INTO config_items (group_id, `key`, value, value_type, label, description, is_secret, order_index) VALUES
(2, 'notification.feishu.webhook_url', '', 'string', '飞书 Webhook URL', '飞书机器人 Webhook 地址', TRUE, 1),
(2, 'notification.enabled', 'true', 'bool', '启用通知', '是否启用消息通知', 'false', 10);
```

---

## 7. 数据库维护

### 7.1 备份策略

**全量备份**（每天）:
```bash
mysqldump -u root -p trendradar_admin > backup_$(date +%Y%m%d).sql
```

**增量备份**（每小时）:
```bash
# 使用 binlog 进行增量备份
```

### 7.2 恢复流程

```bash
# 1. 停止应用服务
systemctl stop trendradar-admin

# 2. 恢复数据库
mysql -u root -p trendradar_admin < backup_20260127.sql

# 3. 重启服务
systemctl start trendradar-admin
```

### 7.3 性能优化

**慢查询日志**:
```sql
-- 开启慢查询日志
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;  -- 超过 2 秒的查询
```

**定期清理**:
```sql
-- 清理 30 天前的审计日志
DELETE FROM audit_logs WHERE created_at < DATE_SUB(NOW(), INTERVAL 30 DAY);

-- 清理已完成的任务记录（保留最近 1000 条）
DELETE FROM task_records
WHERE status IN ('success', 'failure', 'cancelled')
AND id NOT IN (
  SELECT id FROM task_records
  ORDER BY created_at DESC
  LIMIT 1000
);
```

---

## 8. 数据迁移

### 8.1 YAML → MySQL 迁移

**迁移脚本**（Python）:
```python
import yaml
from sqlalchemy import create_engine, text

# 1. 读取 YAML 配置
with open('config/config.yaml', 'r', encoding='utf-8') as f:
    yaml_config = yaml.safe_load(f)

# 2. 连接数据库
engine = create_engine('mysql+pymysql://root:password@localhost/trendradar_admin')

# 3. 迁移配置
with engine.connect() as conn:
    for key, value in yaml_config.items():
        # 转换为配置项
        # ... (迁移逻辑)
        pass
```

---

**文档版本**: v1.0
**最后更新**: 2026-01-27
