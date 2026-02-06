#!/usr/bin/env python3
"""
测试API密钥和端点
"""

import requests
import json

API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"

# 测试不同的API端点
endpoints = [
    "https://api.chatanywhere.tech/v1/images/generations",
    "https://api.openai.com/v1/images/generations",
    "https://api.302.ai/v1/images/generations",
]

test_prompt = "A simple red circle on white background"

for endpoint in endpoints:
    print(f"\n{'='*60}")
    print(f"测试端点: {endpoint}")
    print(f"{'='*60}")
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "dall-e-3",
        "prompt": test_prompt,
        "n": 1,
        "size": "1024x1024",
        "quality": "standard"
    }
    
    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:200]}...")
        
        if response.status_code == 200:
            print("✅ 此端点可用！")
            break
    except Exception as e:
        print(f"❌ 错误: {e}")

print("\n" + "="*60)
print("测试完成")
print("="*60)
