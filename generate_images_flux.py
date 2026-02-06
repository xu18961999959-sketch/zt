#!/usr/bin/env python3
"""
使用Flux API生成小红书配图
"""

import json
import os
import sys
import time
import requests
import base64

# API配置
API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"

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

def generate_image_siliconflow(prompt, output_path, image_num):
    """使用SiliconFlow API生成图片"""
    print(f"\n{'='*60}")
    print(f"生成图片 {image_num}/9")
    print(f"{'='*60}")
    print(f"提示词: {prompt[:80]}...")
    
    # SiliconFlow API endpoint for Flux
    url = "https://api.siliconflow.cn/v1/images/generations"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "black-forest-labs/FLUX.1-schnell",
        "prompt": prompt,
        "image_size": "768x1024",  # 3:4 比例
        "num_inference_steps": 20,
        "guidance_scale": 7.5
    }
    
    try:
        print("发送API请求...")
        response = requests.post(url, headers=headers, json=payload, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            
            # 检查返回格式
            if 'images' in result and len(result['images']) > 0:
                # Base64 格式
                image_data = result['images'][0].get('b64_json') or result['images'][0].get('url')
                
                if image_data.startswith('data:image'):
                    # Data URL格式
                    image_b64 = image_data.split(',')[1]
                    image_bytes = base64.b64decode(image_b64)
                elif image_data.startswith('http'):
                    # URL格式
                    print(f"下载图片从URL: {image_data[:50]}...")
                    img_response = requests.get(image_data, timeout=30)
                    if img_response.status_code == 200:
                        image_bytes = img_response.content
                    else:
                        print(f"❌ 下载图片失败: {img_response.status_code}")
                        return False
                else:
                    # 直接base64
                    image_bytes = base64.b64decode(image_data)
                
                # 保存图片
                with open(output_path, 'wb') as f:
                    f.write(image_bytes)
                
                print(f"✅ 图片已保存: {output_path}")
                return True
            else:
                print(f"❌ API响应格式错误: {result}")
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
        print("用法: python generate_images_flux.py <note_id>")
        print("示例: python generate_images_flux.py 091")
        sys.exit(1)
    
    note_id = sys.argv[1]
    
    # 加载提示词
    data = load_prompts(note_id)
    if not data:
        sys.exit(1)
    
    prompts = data['prompts']
    output_dir = data['output_dir']
    
    print(f"\n{'='*60}")
    print(f"小红书配图自动生成 (Flux API)")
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
        success = generate_image_siliconflow(prompt_data['prompt'], output_path, i)
        
        if success:
            success_count += 1
            print(f"进度: {success_count}/{len(prompts)}")
        else:
            failed_count += 1
            print(f"⚠️ 图片 {i} 生成失败")
            # 失败后仍然继续尝试下一张
        
        # 延迟避免API限制
        if i < len(prompts):
            wait_time = 2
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
    elif success_count > 0:
        print(f"✅ 部分图片生成成功！可以继续上传已生成的图片")
    else:
        print(f"⚠️ 所有图片生成失败，请检查API密钥和端点配置")

if __name__ == "__main__":
    main()
