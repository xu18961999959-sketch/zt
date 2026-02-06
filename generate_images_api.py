#!/usr/bin/env python3
"""
使用API生成小红书配图
串行生成避免并发问题
"""

import json
import os
import sys
import time
import requests
from pathlib import Path

# API配置 - 根据截图信息，这应该是一个OpenAI兼容的API
API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"
# 常见的OpenAI兼容API端点
API_BASE_URL = "https://api.chatanywhere.tech/v1/images/generations"  # 可能的端点1
# 如果上述端点不工作，可以尝试：
# API_BASE_URL = "https://api.openai.com/v1/images/generations"
# 或者其他第三方端点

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

def generate_image_dalle(prompt, output_path, image_num):
    """使用DALL-E风格API生成图片"""
    print(f"\n{'='*60}")
    print(f"生成图片 {image_num}/9")
    print(f"{'='*60}")
    print(f"提示词: {prompt[:100]}...")
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "dall-e-3",
        "prompt": prompt,
        "n": 1,
        "size": "1024x1792",  # 接近3:4比例
        "quality": "standard",
        "response_format": "url"
    }
    
    try:
        print("发送API请求...")
        response = requests.post(API_BASE_URL, headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            image_url = result['data'][0]['url']
            
            print(f"图片生成成功！URL: {image_url[:50]}...")
            
            # 下载图片
            print("下载图片...")
            img_response = requests.get(image_url, timeout=30)
            
            if img_response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(img_response.content)
                print(f"✅ 图片已保存: {output_path}")
                return True
            else:
                print(f"❌ 下载图片失败: {img_response.status_code}")
                return False
        else:
            print(f"❌ API请求失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 生成图片时出错: {e}")
        return False

def generate_image_replicate(prompt, output_path, image_num):
    """使用Replicate API生成图片（备选方案）"""
    print(f"\n{'='*60}")
    print(f"生成图片 {image_num}/9")
    print(f"{'='*60}")
    print(f"提示词: {prompt[:100]}...")
    
    # 这里可以添加Replicate API的调用逻辑
    # 由于API格式不确定，暂时返回False
    print("Replicate API 暂未实现")
    return False

def main():
    if len(sys.argv) < 2:
        print("用法: python generate_images_api.py <note_id>")
        print("示例: python generate_images_api.py 091")
        sys.exit(1)
    
    note_id = sys.argv[1]
    
    # 加载提示词
    data = load_prompts(note_id)
    if not data:
        sys.exit(1)
    
    prompts = data['prompts']
    output_dir = data['output_dir']
    
    print(f"\n{'='*60}")
    print(f"小红书配图自动生成")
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
            print(f"\n图片 {i}/9 已存在，跳过: {output_path}")
            success_count += 1
            continue
        
        # 生成图片
        success = generate_image_dalle(prompt_data['prompt'], output_path, i)
        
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
        print("所有图片生成成功！")
        print(f"\n下一步请运行上传脚本:")
        print(f"cd /Users/xusheng/Desktop/视频素材/课程/智能体/00\\ skill/0107\\ 小红书")
        print(f"python upload_to_feishu.py --note_id {note_id}")
    else:
        print(f"⚠️ 有 {failed_count} 张图片生成失败，请检查错误信息")

if __name__ == "__main__":
    main()
