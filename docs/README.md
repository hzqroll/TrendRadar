# TrendRadar 文档

欢迎来到 TrendRadar 项目文档。本文档集旨在为开发者、贡献者和用户提供全面的系统说明，重点介绍**存储抽象层**和**通知系统**。

## 文档目录

### 📖 快速开始
- [用户安装指南](user/installation.md) - 快速安装 TrendRadar
- [配置详解](user/configuration.md) - 详细配置说明
- [使用指南](user/usage.md) - 日常使用说明

### 🏗️ 架构文档
- [系统架构概览](architecture/overview.md) - 整体架构设计
- [存储抽象层详解](architecture/storage.md) **⭐ 重点** - 存储系统设计
- [通知系统详解](architecture/notification.md) **⭐ 重点** - 多渠道通知架构
- [MCP 服务器架构](architecture/mcp-server.md) - MCP 工具服务器

### 🔌 API 文档
- [核心 API 参考](api/core-apis.md) - AppContext 和核心接口
- [存储 API 参考](api/storage-apis.md) - 存储管理器 API
- [通知 API 参考](api/notification-apis.md) - 通知调度器 API

### 👨‍💻 开发指南
- [开发环境搭建](development/setup.md) - 设置开发环境
- [模块开发指南](development/module-guide.md) - 模块开发规范
- [测试指南](development/testing.md) - 测试说明

### 🚀 部署文档
- [本地部署](deployment/local.md) - 本地运行 TrendRadar
- [Docker 部署](deployment/docker.md) - 使用 Docker 部署
- [云端部署](deployment/cloud.md) - GitHub Actions 自动化部署

## 项目概览

**TrendRadar** 是一个基于 Python 的热点新闻聚合与分析系统，具有以下特性：

- 📰 **11+ 平台热榜抓取**：支持知乎、微博、B站等主流平台
- 🔍 **智能关键词过滤**：4种语法支持，灵活配置关注词
- 📊 **加权排名算法**：rank/frequency/hotness 三因素权重计算
- 📢 **9+ 通知渠道**：飞书、钉钉、企业微信、Telegram、邮件等
- 🤖 **AI 智能分析**：基于 LiteLLM 支持 100+ 大型语言模型
- 💾 **灵活存储方案**：本地 + S3兼容远程存储（R2/OSS/COS/S3）
- 🔧 **MCP 工具服务器**：20+ AI 分析工具，支持 STDIO/HTTP 双模式

### 核心架构

```
trendradar/
├── ai/           # AI 分析与翻译
├── core/         # 核心业务逻辑
├── crawler/      # 数据抓取
├── notification/ # 多渠道通知分发
├── report/       # 报告生成
├── storage/      # 存储抽象层
└── utils/        # 工具函数

mcp_server/       # MCP 工具服务器
├── services/     # 数据访问层
├── tools/        # 20+ MCP 工具实现
└── utils/        # 日期解析、验证
```

### 版本信息

- **当前版本**: v5.3.0
- **Python 要求**: >= 3.10
- **主要依赖**:
  - FastMCP >= 2.12.0
  - LiteLLM >= 1.57.0
  - Boto3 >= 1.35.0

## 维护重点

为了确保系统的长期可维护性，本文档特别强调以下两个核心子系统：

### 1. 存储抽象层

存储抽象层提供了统一的数据持久化接口，支持：
- 本地文件系统存储
- S3 兼容的远程存储（Cloudflare R2、阿里云 OSS、腾讯云 COS、AWS S3）
- SQLite 数据库支持
- 自动数据同步和清理

**详细文档**: [存储抽象层详解](architecture/storage.md)

### 2. 通知系统

多渠道通知系统提供了灵活的消息分发能力：
- 9+ 内置通知渠道
- 多账号配置支持（`;` 分隔符）
- 智能消息分批（自动适配各平台消息大小限制）
- 时间窗口控制和去重机制
- 消息模板渲染和格式化

**详细文档**: [通知系统详解](architecture/notification.md)

## 快速链接

- [GitHub 仓库](https://github.com/sansan0/TrendRadar)
- [更新日志](../CHANGELOG.md)
- [许可证](../LICENSE)

## 贡献指南

欢迎贡献代码和改进建议！请查看：
- [开发环境搭建](development/setup.md)
- [模块开发指南](development/module-guide.md)

## 文档维护

本文档随项目演进持续更新。如发现文档问题或需要补充，请提交 Issue 或 PR。
