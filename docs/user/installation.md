# 安装指南

## 目录
- [系统要求](#系统要求)
- [本地安装](#本地安装)
- [Docker 安装](#docker-安装)
- [GitHub Actions 部署](#github-actions-部署)
- [验证安装](#验证安装)

## 系统要求

- **Python**: >= 3.10
- **操作系统**: macOS / Linux / Windows
- **内存**: 至少 512MB
- **磁盘**: 至少 100MB 可用空间

## 本地安装

### 方法 1：自动安装脚本（推荐）

**Mac/Linux**:
```bash
git clone https://github.com/sansan0/TrendRadar.git
cd TrendRadar
chmod +x setup-mac.sh
./setup-mac.sh
```

**Windows**:
```bash
git clone https://github.com/sansan0/TrendRadar.git
cd TrendRadar
setup-windows.bat
```

### 方法 2：手动安装

#### 1. 安装依赖

**Mac/Linux**:
```bash
# 安装 Python 3.10+
# macOS
brew install python@3.10

# Ubuntu/Debian
sudo apt update
sudo apt install python3.10 python3-pip
```

**Windows**:
从 [python.org](https://www.python.org/) 下载安装 Python 3.10+

#### 2. 安装 UV（推荐）

```bash
# Mac/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### 3. 克隆仓库并安装

```bash
git clone https://github.com/sansan0/TrendRadar.git
cd TrendRadar

# 使用 UV 安装
uv pip install -e .

# 或使用 pip
pip install -e .
```

### 配置文件

#### 1. 复制配置文件

```bash
cp config/config.yaml.example config/config.yaml
cp config/frequency_words.txt.example config/frequency_words.txt
```

#### 2. 编辑配置文件

`config/config.yaml`:
```yaml
app:
  timezone: Asia/Shanghai
  version_check_enabled: true

crawler:
  enabled: true
  request_interval: 1000
  use_proxy: false

notification:
  enabled: true
  # 配置你的 webhook
  feishu_webhook_url: "your-webhook-url"
```

`config/frequency_words.txt`:
```
华为
+手机
!广告
@10
```

## Docker 安装

### 1. 安装 Docker

**Mac**:
下载 [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop)

**Linux**:
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
```

**Windows**:
下载 [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)

### 2. 构建镜像

```bash
cd TrendRadar
docker build -f docker/Dockerfile -t trendradar:latest .
```

### 3. 运行容器

```bash
docker run -d --name trend-radar \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/output:/app/output \
  -e ENABLE_CRAWLER=true \
  -e ENABLE_NOTIFICATION=true \
  wantcat/trendradar:latest
```

### 4. 使用 Docker Compose（推荐）

```bash
cd TrendRadar
docker-compose up -d
```

## GitHub Actions 部署

### 1. Fork 仓库

访问 [github.com/sansan0/TrendRadar](https://github.com/sansan0/TrendRadar)，点击 Fork

### 2. 配置 Secrets

在你的仓库中设置：`Settings → Secrets and variables → Actions`

添加以下 Secrets：
- `FEISHU_WEBHOOK_URL`
- `S3_BUCKET_NAME`（可选，用于远程存储）
- `S3_ACCESS_KEY_ID`（可选）
- `S3_SECRET_ACCESS_KEY`（可选）
- `S3_ENDPOINT_URL`（可选）

### 3. 启用 Actions

1. 进入 `Actions` 标签页
2. 启用 "Workflow runs"
3. Workflow 会自动每小时运行一次

### 4. 查看结果

每次运行会在仓库的 `output/` 目录生成数据文件。

## 验证安装

### 1. 测试爬虫

```bash
python -m trendradar
```

成功运行后会看到：
```
TrendRadar v5.3.0 配置加载完成
监控平台数量: 11
时区: Asia/Shanghai
当前北京时间: 2026-01-22 09:30:00
开始爬取数据...
```

### 2. 测试 MCP 服务器

```bash
python -m mcp_server.server
```

成功运行后会看到：
```
====================================================
  TrendRadar MCP Server - FastMCP 2.0
====================================================
  传输模式: STDIO
  协议: MCP over stdio (标准输入输出)
  项目目录: /path/to/TrendRadar
```

### 3. 测试 Docker

```bash
docker logs trend-radar
```

应该看到正常的运行日志。

## 升级指南

### 升级到最新版本

```bash
cd TrendRadar
git pull origin master
uv pip install -e .
```

### Docker 升级

```bash
docker pull wantcat/trendradar:latest
docker stop trend-radar
docker rm trend-radar
# 重新运行容器
```

## 卸载

### 本地卸载

```bash
# 停止进程
pkill -f trendradar

# 删除虚拟环境
rm -rf .venv

# 删除配置和输出
rm -rf config output
```

### Docker 卸载

```bash
docker stop trend-radar
docker rm trend-radar
docker rmi wantcat/trendradar:latest
```

## 相关文档

- [配置详解](configuration.md)
- [使用指南](usage.md)
- [开发环境搭建](../development/setup.md)
