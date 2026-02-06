#!/usr/bin/env python3
"""
使用AllAPI.store的Gemini图片生成API
"""

import json
import os
import sys
import time
import requests
import base64
from PIL import Image
from io import BytesIO

# API配置
API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"
API_BASE_URL = "https://allapi.store"

def load_prompts(note_id):
    """加载提示词JSON文件"""
    base_dir = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书矩阵内容生成器/xiaohongshu-store-marketing/output"
    json_file = os.path.join(base_dir, f"note{note_id}_prompts.json")
    
    if not os.path.exists(json_file):
        print(f"错误：找不到提示词文件 {json_file}")
        return None
    
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data

def compress_image(image_bytes, target_size_kb=400, quality_start=85):
    """
    智能压缩图片
    
    参数:
        image_bytes: 原始图片字节数据
        target_size_kb: 目标文件大小（KB），默认400KB
        quality_start: 起始质量（默认85%）
    
    返回:
        压缩后的图片字节数据
    """
    img = Image.open(BytesIO(image_bytes))
    
    # 如果原图已经小于目标大小，直接返回
    original_size = len(image_bytes) / 1024
    if original_size <= target_size_kb:
        return image_bytes
    
    # 逐步降低质量直到达到目标大小
    quality = quality_start
    while quality > 50:  # 最低质量50%
        output = BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        compressed = output.getvalue()
        compressed_size = len(compressed) / 1024
        
        if compressed_size <= target_size_kb:
            print(f"   压缩: {original_size:.1f} KB → {compressed_size:.1f} KB (质量 {quality}%, 节省 {(1-compressed_size/original_size)*100:.1f}%)")
            return compressed
        
        quality -= 5
    
    # 如果质量降到50%还是太大，就返回质量50%的版本
    output = BytesIO()
    img.save(output, format='JPEG', quality=50, optimize=True)
    compressed = output.getvalue()
    compressed_size = len(compressed) / 1024
    print(f"   压缩: {original_size:.1f} KB → {compressed_size:.1f} KB (质量 50%, 节省 {(1-compressed_size/original_size)*100:.1f}%)")
    return compressed

def generate_image_gemini(prompt, output_path, image_num):
    """使用Gemini API生成图片"""
    print(f"\n{'='*60}")
    print(f"生成图片 {image_num}/9")
    print(f"{'='*60}")
    print(f"提示词: {prompt[:80]}...")
    
    # Gemini API endpoint
    url = f"{API_BASE_URL}/v1beta/models/gemini-3-pro-image-preview:generateContent?key={API_KEY}"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }
    
    try:
        print("发送API请求...")
        response = requests.post(url, headers=headers, json=payload, timeout=120)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            # 解析Gemini响应
            # 预期格式: {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": "base64..."}}]}}]}
            if 'candidates' in result and len(result['candidates']) > 0:
                parts = result['candidates'][0].get('content', {}).get('parts', [])
                
                for part in parts:
                    if 'inlineData' in part:
                        image_b64 = part['inlineData']['data']
                        mime_type = part['inlineData'].get('mimeType', 'image/png')
                        
                        
                        # 解码base64图片
                        image_bytes = base64.b64decode(image_b64)
                        original_size = len(image_bytes) / 1024
                        
                        # 压缩图片（目标400KB，质量85%起始）
                        compressed_bytes = compress_image(image_bytes, target_size_kb=400, quality_start=85)
                        
                        # 保存压缩后的图片
                        with open(output_path, 'wb') as f:
                            f.write(compressed_bytes)
                        
                        final_size = len(compressed_bytes) / 1024  # KB
                        print(f"✅ 图片已保存: {output_path} ({final_size:.1f} KB)")
                        return True
                
                print(f"❌ 响应中未找到图片数据")
                print(f"响应内容: {json.dumps(result, indent=2, ensure_ascii=False)[:500]}...")
                return False
            else:
                print(f"❌ API响应格式错误")
                print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)[:500]}...")
                return False
        else:
            print(f"❌ API请求失败: {response.status_code}")
            print(f"响应: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"❌ 生成图片时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    if len(sys.argv) < 2:
        print("用法: python generate_images_allapi.py <note_id>")
        print("示例: python generate_images_allapi.py 091")
        sys.exit(1)
    
    note_id = sys.argv[1]
    
    # 加载提示词
    data = load_prompts(note_id)
    if not data:
        sys.exit(1)
    
    prompts = data['prompts']
    output_dir = data['output_dir']
    
    print(f"\n{'='*60}")
    print(f"小红书配图自动生成 (AllAPI Gemini)")
    print(f"{'='*60}")
    print(f"笔记ID: {note_id}")
    print(f"标题: {data['note_data']['title']}")
    print(f"图片保存目录: {output_dir}")
    print(f"需要生成 {len(prompts)} 张图片")
    print(f"{'='*60}\n")
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    success_count = 0
    failed_count = 0
    
    # 串行生成每张图片
    for i, prompt_data in enumerate(prompts, 1):
        output_path = os.path.join(output_dir, f"p{i}.jpg")
        
        # 如果文件已存在，跳过
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path) / 1024  # KB
            print(f"\n✓ 图片 {i}/9 已存在，跳过: p{i}.jpg ({file_size:.1f} KB)")
            success_count += 1
            continue
        
        # 生成图片
        success = generate_image_gemini(prompt_data['prompt'], output_path, i)
        
        if success:
            success_count += 1
            print(f"进度: {success_count}/{len(prompts)}")
        else:
            failed_count += 1
            print(f"⚠️ 图片 {i} 生成失败")
        
        # 延迟避免API限制
        if i < len(prompts):
            wait_time = 3
            print(f"等待 {wait_time} 秒后继续...")
            time.sleep(wait_time)
    
    # 总结
    print(f"\n{'='*60}")
    print(f"生成完成！")
    print(f"{'='*60}")
    print(f"✅ 成功: {success_count}/{len(prompts)}")
    print(f"❌ 失败: {failed_count}/{len(prompts)}")
    print(f"{'='*60}\n")
    
    if success_count == len(prompts):
        print("🎉 所有图片生成成功！")
        print(f"\n下一步请运行上传脚本:")
        print(f"cd /Users/xusheng/Desktop/视频素材/课程/智能体/00\\ skill/0107\\ 小红书")
        print(f"python upload_to_feishu.py --note_id {note_id}")
    elif success_count > 0:
        print(f"✅ 已生成 {success_count} 张图片")
        print(f"可以重新运行此脚本继续生成剩余图片（已存在的图片会自动跳过）")
    else:
        print(f"⚠️ 所有图片生成失败，请检查API密钥和网络连接")

if __name__ == "__main__":
    main()
