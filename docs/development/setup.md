# 开发环境搭建

## 目录
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [开发工具](#开发工具)
- [调试技巧](#调试技巧)
- [测试](#测试)

## 环境要求

- Python >= 3.10
- UV (推荐的 Python 包管理器)
- Git

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/sansan0/TrendRadar.git
cd TrendRadar
```

### 2. 自动安装（推荐）

**Mac/Linux**:
```bash
chmod +x setup-mac.sh
./setup-mac.sh
```

**Windows**:
```bash
setup-windows.bat
```

这些脚本会：
1. 安装 UV（如果未安装）
2. 创建虚拟环境 `.venv/`
3. 安装所有依赖

### 3. 手动安装

如果自动脚本失败，可手动安装：

```bash
# 安装 UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
uv pip install -e .
```

### 4. 配置文件

复制并编辑配置文件：

```bash
cp config/config.yaml.example config/config.yaml
cp config/frequency_words.txt.example config/frequency_words.txt
```

## 开发工具

### IDE 推荐

**PyCharm**（推荐）:
- 内置 Python 支持
- 强大的调试器
- 代码补全和重构

**VS Code**:
- 安装 Python 扩展
- 推荐使用 Pylance

### MCP 工具

**安装 MCP Inspector**（测试 MCP 工具）:
```bash
npm install -g @modelcontextprotocol/inspector
```

**连接到 MCP 服务器**:
```bash
# STDIO 模式
mcp-inspector python -m mcp_server.server

# HTTP 模式
mcp-inspector http://localhost:3333/mcp
```

## 调试技巧

### 1. 启用调试模式

在 `config/config.yaml` 中设置：
```yaml
debug: true
```

或在环境变量中：
```bash
DEBUG=true python -m trendradar
```

### 2. 查看详细日志

```bash
# 启用详细日志
export LOG_LEVEL=DEBUG
python -m trendradar
```

### 3. 单步调试

使用 PyCharm 或 VS Code 的调试器：

**断点位置**：
- `trendradar/__main__.py:main()` - 主入口
- `trendradar/__main__.py:NewsAnalyzer.run()` - 主流程
- `trendradar/crawler/fetcher.py:crawl_websites()` - 数据抓取

### 4. 测试单个模块

```python
# 测试数据抓取
from trendradar.crawler import DataFetcher

fetcher = DataFetcher(proxy_url=None)
results, id_to_name, failed_ids = fetcher.crawl_websites(
    ids=[("zhihu", "知乎")],
    request_interval=1000
)
print(results)
```

## 测试

### 运行爬虫

```bash
# 基本运行
python -m trendradar

# 或安装后运行
trendradar
```

### 运行 MCP 服务器

```bash
# STDIO 模式（默认）
python -m mcp_server.server

# HTTP 模式
python -m mcp_server.server --transport http --host 0.0.0.0 --port 3333
```

### Docker 测试

```bash
# 构建镜像
docker build -f docker/Dockerfile -t trendradar .

# 运行容器
docker run -d --name trend-radar \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/output:/app/output \
  wantcat/trendradar:latest

# 查看日志
docker logs trend-radar

# 进入容器
docker exec -it trend-radar bash
```

## 开发工作流

### 1. 修改代码

```bash
# 编辑代码
vim trendradar/core/analyzer.py

# 重新安装（开发模式）
uv pip install -e .
```

### 2. 运行测试

```bash
# 测试爬虫
python -m trendradar

# 测试 MCP 服务器
python -m mcp_server.server
```

### 3. 提交代码

```bash
git add .
git commit -m "feat: 添加新功能"
git push
```

## 常见问题

### 问题：UV 安装失败

```bash
# 使用 pip 安装
pip install -e .
```

### 问题：依赖冲突

```bash
# 清理缓存
pip cache purge

# 重新安装
uv pip install -e . --refresh
```

### 问题：Docker 构建失败

```bash
# 清理 Docker 缓存
docker system prune -a

# 重新构建
docker build --no-cache -f docker/Dockerfile -t trendradar .
```

## 相关文档

- [模块开发指南](module-guide.md)
- [系统架构概览](../architecture/overview.md)
- [配置详解](../user/configuration.md)
