#!/bin/bash
# TrendRadar 启动脚本

# 确保在项目目录中
cd "$(dirname "$0")"

# 使用虚拟环境的 Python 运行
exec .venv/bin/python -m trendradar "$@"
