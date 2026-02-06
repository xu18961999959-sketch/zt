#!/usr/bin/env python3
"""
使用浏览器自动化生成小红书配图
避免API并发限制问题
"""

import json
import os
import sys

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

def main():
    if len(sys.argv) < 2:
        print("用法: python generate_images_browser.py <note_id>")
        print("示例: python generate_images_browser.py 091")
        sys.exit(1)
    
    note_id = sys.argv[1]
    
    # 加载提示词
    data = load_prompts(note_id)
    if not data:
        sys.exit(1)
    
    prompts = data['prompts']
    output_dir = data['output_dir']
    
    print(f"笔记ID: {note_id}")
    print(f"标题: {data['note_data']['title']}")
    print(f"图片保存目录: {output_dir}")
    print(f"需要生成 {len(prompts)} 张图片")
    print()
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 输出浏览器自动化指令
    print("=" * 60)
    print("浏览器自动化任务")
    print("=" * 60)
    print()
    print("任务说明：")
    print("1. 打开 Gemini 图片生成页面")
    print("2. 逐个输入以下提示词并生成图片")
    print("3. 等待图片生成完成")
    print("4. 点击图片放大，然后下载保存")
    print(f"5. 保存文件名格式: p1.jpg, p2.jpg, ..., p9.jpg")
    print(f"6. 保存到目录: {output_dir}")
    print()
    print("=" * 60)
    
    # 输出所有提示词
    for i, prompt_data in enumerate(prompts, 1):
        print(f"\n【图片 {i}/9 - Page {prompt_data['page']}】")
        print(f"类型: {prompt_data['type'].upper()}")
        print(f"保存为: p{i}.jpg")
        print()
        print("提示词:")
        print("-" * 60)
        print(prompt_data['prompt'])
        print("-" * 60)
        print()
        if i < len(prompts):
            print("✅ 生成完成后，继续下一张...\n")
    
    print("=" * 60)
    print("完成所有图片生成后，请运行上传脚本:")
    print(f"python upload_to_feishu.py --note_id {note_id}")
    print("=" * 60)

if __name__ == "__main__":
    main()
