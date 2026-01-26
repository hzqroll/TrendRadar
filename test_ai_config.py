#!/usr/bin/env python
# coding=utf-8
"""
测试 AI 配置是否正确

验证 config.yaml 中的 AI 配置并测试调用
"""

import os
from trendradar.ai.client import AIClient

# 从 config.yaml 中读取的 AI 配置
AI_CONFIG = {
    "MODEL": "zai/glm-4.7",
    "API_KEY": "6e6fba8486134aacaa3ba268ae35ef48.PmD75e4wdeJMG6sf",
    "API_BASE": "",
    "TEMPERATURE": 0.7,
    "MAX_TOKENS": 2000,
}

def test_ai_config():
    """测试 AI 配置"""

    print("=" * 60)
    print("测试 AI 配置")
    print("=" * 60)
    print(f"模型: {AI_CONFIG['MODEL']}")
    print(f"API Key: {AI_CONFIG['API_KEY'][:20]}...")
    print(f"API Base: {AI_CONFIG['API_BASE'] or '(使用默认端点)'}")
    print(f"Temperature: {AI_CONFIG['TEMPERATURE']}")
    print(f"Max Tokens: {AI_CONFIG['MAX_TOKENS']}")
    print("=" * 60)
    print()

    # 创建 AI 客户端
    client = AIClient(AI_CONFIG)

    # 验证配置
    is_valid, error_msg = client.validate_config()
    if not is_valid:
        print(f"❌ 配置验证失败: {error_msg}")
        return False

    print("✅ 配置验证通过")
    print()

    # 测试简单对话
    print("正在测试 AI 调用...")
    print("-" * 40)

    messages = [
        {"role": "system", "content": "你是一个友好的 AI 助手。"},
        {"role": "user", "content": "你好！请用一句话介绍你自己。"}
    ]

    try:
        response = client.chat(messages)
        print(f"AI 回复: {response}")
        print()
        print("=" * 60)
        print("✅ AI 配置测试成功！")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"❌ AI 调用失败: {e}")
        print()
        print("可能的原因:")
        print("  1. API Key 错误或已过期")
        print("  2. 模型名称错误 (zai/glm-4.7)")
        print("  3. 网络连接问题")
        print("  4. API 余额不足")
        print("=" * 60)
        return False


if __name__ == "__main__":
    test_ai_config()
