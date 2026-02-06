#!/usr/bin/env python3
"""
使用外部API生成小红书风格图片
API: https://allapi.store
Model: gemini-3-pro-image-preview
"""

import requests
import base64
import os
import time

# API配置
API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"
API_BASE_URL = "https://allapi.store"
MODEL = "gemini-3-pro-image-preview"

# 输出目录
OUTPUT_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书矩阵内容生成器/xiaohongshu-store-marketing/output/note013_images"

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Note 013 - Final 2 images (P2, P3 only)
PROMPTS = [
    {"page": 2, "filename": "p2.jpg", "prompt": "Xiaohongshu card (900x1200px). Solid pale lavender background (#E6E6FA). Large pale lavender quotation marks top-left. Page 2/9. HUGE bold BLACK text centered: '这个问题 很多人纠结 我来告诉你'. Minimal clean aesthetic, black text only."},
    
    {"page": 3, "filename": "p3.jpg", "prompt": "White Xiaohongshu content page (900x1200px). White background. Page 3/9. Red label '市直优势：'. Left-aligned black list: • 平台好晋升快 • 接触层级高 • 资源多机会多 • 相对稳定. Information-dense authentic XHS layout."}
]


def generate_image(prompt_data):
    """调用API生成图片 - 使用正确的Gemini格式"""
    
    url = f"{API_BASE_URL}/v1beta/models/{MODEL}:generateContent"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": prompt_data["prompt"]
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["IMAGE"]
        }
    }
    
    print(f"🎨 生成 Page {prompt_data['page']}: {prompt_data['filename']}...")
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        
        # Gemini API返回图片在candidates中
        if "candidates" in result and len(result["candidates"]) > 0:
            candidate = result["candidates"][0]
            
            if "content" in candidate and "parts" in candidate["content"]:
                for part in candidate["content"]["parts"]:
                    if "inlineData" in part and "data" in part["inlineData"]:
                        # 解码base64图片数据
                        image_data = part["inlineData"]["data"]
                        image_bytes = base64.b64decode(image_data)
                        
                        output_path = os.path.join(OUTPUT_DIR, prompt_data["filename"])
                        with open(output_path, 'wb') as f:
                            f.write(image_bytes)
                        
                        print(f"✅ 成功保存: {output_path}")
                        return True
        
        print(f"❌ 未找到图片数据")
        print(f"   响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        return False
        
    except requests.exceptions.RequestException as e:
        print(f"❌ API请求失败: {e}")
        if hasattr(e, 'response') and e.response:
            print(f"   响应内容: {e.response.text}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print("小红书风格图片生成 - 使用外部API")
    print("=" * 60)
    print(f"输出目录: {OUTPUT_DIR}")
    print(f"总共需要生成: {len(PROMPTS)} 张图片")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    for i, prompt_data in enumerate(PROMPTS, 1):
        print(f"\n[{i}/{len(PROMPTS)}]")
        
        if generate_image(prompt_data):
            success_count += 1
        else:
            fail_count += 1
        
        # 添加延迟避免速率限制
        if i < len(PROMPTS):
            print("⏳ 等待3秒...")
            time.sleep(3)
    
    print("\n" + "=" * 60)
    print("生成完成！")
    print(f"✅ 成功: {success_count} 张")
    print(f"❌ 失败: {fail_count} 张")
    print("=" * 60)
    
    if success_count == len(PROMPTS):
        print("\n🎉 所有图片生成成功！")
        print(f"📁 图片保存在: {OUTPUT_DIR}")
        print("\n下一步:")
        print("运行: python3 upload_to_feishu.py --note_id 145")


if __name__ == "__main__":
    main()
