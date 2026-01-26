#!/usr/bin/env python
# coding=utf-8
"""
测试邮件发送功能

使用 config.yaml 中的邮件配置测试 send_to_email 方法
"""

from datetime import datetime
from pathlib import Path

# 导入 send_to_email 函数
from trendradar.notification.senders import send_to_email

# 从 config.yaml 中读取的邮件配置
EMAIL_CONFIG = {
    "from": "haozongqiang@foxmail.com",
    "password": "oggylatwyggicagj",
    "to": "haozongqiang@foxmail.com",
    "smtp_server": "smtp.qq.com",
    "smtp_port": "465"
}

def test_email_sending():
    """测试邮件发送"""

    # 使用现有的 HTML 文件进行测试
    html_file_path = "/Users/roll/code/github/TrendRadar/output/index.html"

    # 检查文件是否存在
    if not Path(html_file_path).exists():
        print(f"错误：HTML 文件不存在: {html_file_path}")
        print("请先运行一次爬虫生成 HTML 报告：")
        print("  python -m trendradar")
        return False

    print("=" * 60)
    print("测试邮件发送功能")
    print("=" * 60)
    print(f"发件人: {EMAIL_CONFIG['from']}")
    print(f"收件人: {EMAIL_CONFIG['to']}")
    print(f"SMTP 服务器: {EMAIL_CONFIG['smtp_server']}:{EMAIL_CONFIG['smtp_port']}")
    print(f"HTML 文件: {html_file_path}")
    print("=" * 60)
    print()

    # 调用 send_to_email 函数
    success = send_to_email(
        from_email=EMAIL_CONFIG['from'],
        password=EMAIL_CONFIG['password'],
        to_email=EMAIL_CONFIG['to'],
        report_type="测试报告",
        html_file_path=html_file_path,
        custom_smtp_server=EMAIL_CONFIG['smtp_server'],
        custom_smtp_port=int(EMAIL_CONFIG['smtp_port']),
        get_time_func=datetime.now
    )

    print()
    print("=" * 60)
    if success:
        print("✅ 邮件发送测试成功！")
        print(f"请检查收件箱: {EMAIL_CONFIG['to']}")
    else:
        print("❌ 邮件发送测试失败！")
        print("请检查：")
        print("  1. 邮箱密码/授权码是否正确")
        print("  2. SMTP 服务器地址和端口是否正确")
        print("  3. 网络连接是否正常")
        print("  4. 邮箱是否开启了 SMTP 服务")
    print("=" * 60)

    return success


if __name__ == "__main__":
    test_email_sending()
