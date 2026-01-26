#!/bin/bash
# 清除环境变量后运行 TrendRadar

# 删除可能干扰的 EMAIL 环境变量
unset EMAIL_PASSWORD
unset EMAIL_FROM
unset EMAIL_TO
unset EMAIL_SMTP_SERVER
unset EMAIL_SMTP_PORT

# 运行 TrendRadar
python -m trendradar "$@"
