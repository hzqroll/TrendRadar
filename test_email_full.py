#!/usr/bin/env python
# coding=utf-8
"""
完整测试邮件发送配置
"""

import os
import sys
import smtplib
from datetime import datetime

# 测试加载配置
from trendradar.core import load_config

print("=" * 60)
print("完整邮件发送测试")
print("=" * 60)

# 加载配置
config = load_config()

# 提取邮件配置
from_email = config.get("EMAIL_FROM")
password = config.get("EMAIL_PASSWORD")
to_email = config.get("EMAIL_TO")
smtp_server = config.get("EMAIL_SMTP_SERVER") or "smtp.qq.com"
smtp_port = config.get("EMAIL_SMTP_PORT") or "465"

print(f"\n=== 配置信息 ===")
print(f"发件人: {repr(from_email)}")
print(f"密码: {repr(password)}")
print(f"收件人: {repr(to_email)}")
print(f"SMTP: {smtp_server}:{smtp_port}")

# 检查非ASCII字符
print(f"\n=== 字符检查 ===")
if from_email and any(ord(c) > 127 for c in from_email):
    print(f"❌ 发件人包含非ASCII字符")
    for i, c in enumerate(from_email):
        if ord(c) > 127:
            print(f"   位置 {i}: {repr(c)} (U+{ord(c):04X})")
else:
    print(f"✅ 发件人: 纯ASCII")

if password and any(ord(c) > 127 for c in password):
    print(f"❌ 密码包含非ASCII字符")
    for i, c in enumerate(password):
        if ord(c) > 127:
            print(f"   位置 {i}: {repr(c)} (U+{ord(c):04X})")
else:
    print(f"✅ 密码: 纯ASCII")

# 测试SMTP认证字符串
print(f"\n=== SMTP认证字符串 ===")
auth_str = f"\0{from_email}\0{password}"
print(f"Auth string: {repr(auth_str)}")
print(f"Length: {len(auth_str)}")

# 找到位置30-31的字符
if len(auth_str) > 31:
    chars_30_31 = auth_str[30:32]
    print(f"位置30-31: {repr(chars_30_31)}")
    print(f"字符代码: {[ord(c) for c in chars_30_31]}")
    if any(ord(c) > 127 for c in chars_30_31):
        print(f"❌ 位置30-31包含非ASCII字符!")

# 测试编码
try:
    encoded = auth_str.encode('ascii')
    print(f"✅ ASCII编码成功")
except UnicodeEncodeError as e:
    print(f"❌ ASCII编码失败")
    print(f"   位置: {e.start}-{e.end}")
    print(f"   字符: {repr(auth_str[e.start:e.end])}")
    print(f"   代码: {ord(auth_str[e.start])}")
    sys.exit(1)

# 测试实际连接
print(f"\n=== 测试SMTP连接 ===")
try:
    print(f"连接到 {smtp_server}:{smtp_port} (SSL)...")
    server = smtplib.SMTP_SSL(smtp_server, int(smtp_port), timeout=30)
    server.set_debuglevel(0)
    server.ehlo()

    print(f"登录...")
    server.login(from_email, password)

    print(f"✅ 登录成功！")
    server.quit()

    print(f"\n" + "=" * 60)
    print(f"✅ 邮件配置完全正常，可以发送邮件！")
    print("=" * 60)

except smtplib.SMTPAuthenticationError as e:
    print(f"❌ 认证失败: {e}")
    print(f"   请检查邮箱和授权码是否正确")

except UnicodeEncodeError as e:
    print(f"❌ Unicode编码错误: {e}")
    print(f"   位置: {e.start}-{e.end}")
    print(f"   问题字符: {repr(e.object[e.start:e.end])}")

except Exception as e:
    print(f"❌ 其他错误: {e}")
    import traceback
    traceback.print_exc()
