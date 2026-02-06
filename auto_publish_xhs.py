#!/usr/bin/env python3
"""
自动化小红书内容发布脚本
功能：
1. 随机选择一篇未使用的小红书笔记
2. 解析笔记内容
3. 生成图片提示词
4. 返回提示词，供后续生成图片
"""

import os
import re
import json
import random

BASE_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书矩阵内容生成器/xiaohongshu-store-marketing/output"
LOG_FILE = os.path.join(BASE_DIR, "1")

NOTE_FILES = [
    os.path.join(BASE_DIR, "正图教育_小红书笔记_001-020.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_021-040.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_041-060.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_061-080.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_081-100.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_101-120.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_121-140.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_141-160.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_161-180.md"),
    os.path.join(BASE_DIR, "正图教育_小红书笔记_181-200.md"),
    os.path.join(BASE_DIR, "viral_trend_notes.md"),
]

def get_used_notes():
    """读取已使用的笔记ID"""
    if not os.path.exists(LOG_FILE):
        return set()
    
    with open(LOG_FILE, 'r', encoding='utf-8') as f:
        content = f.read().strip()
        if not content:
            return set()
        return set(content.split('\n'))

def get_all_available_notes():
    """获取所有可用的笔记ID（001-100）"""
    all_notes = []
    pattern = re.compile(r'## 【笔记(\d{3})】')
    
    for note_file in NOTE_FILES:
        if not os.path.exists(note_file):
            continue
        
        with open(note_file, 'r', encoding='utf-8') as f:
            content = f.read()
            matches = pattern.findall(content)
            all_notes.extend(matches)
    
    return all_notes

def parse_note_content(note_id):
    """解析笔记内容"""
    note_pattern = f"## 【笔记{note_id}】"
    
    for note_file in NOTE_FILES:
        if not os.path.exists(note_file):
            continue
        
        with open(note_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if note_pattern not in content:
            continue
        
        # 找到笔记部分
        start_idx = content.find(note_pattern)
        next_note_match = re.search(r'\n## 【笔记\d{3}】', content[start_idx + len(note_pattern):])
        if next_note_match:
            end_idx = start_idx + len(note_pattern) + next_note_match.start()
        else:
            end_idx = len(content)
        
        note_section = content[start_idx:end_idx]
        
        # 提取标题
        title = f"笔记{note_id}"
        # 尝试旧格式标题
        title_match = re.search(r'- \*\*标题A\*\*：(.+)', note_section)
        if not title_match:
            title_match = re.search(r'- \*\*标题B\*\*：(.+)', note_section)
        if not title_match:
            title_match = re.search(r'- \*\*标题C\*\*：(.+)', note_section)
        
        if title_match:
            title = title_match.group(1).strip()
        else:
            # 尝试新格式标题 (### 选题)
            title_match_new = re.search(r'### 选题\s*\n(.+)', note_section)
            if title_match_new:
                title = title_match_new.group(1).strip()
        
        # 提取正文内容和标签
        main_content = ""
        tags = []
        image_descriptions = []

        # 尝试旧格式正文
        content_match = re.search(r'### 正文内容\s*\n(.*?)\n### 配图说明', note_section, re.DOTALL)
        if content_match:
            main_content = content_match.group(1).strip()
            # 旧格式标签
            tags_match = re.search(r'### 话题标签\s*\n```\s*\n(.+?)\n```', note_section, re.DOTALL)
            if tags_match:
                tags_str = tags_match.group(1).strip()
                tags = [t.strip() for t in tags_str.split('#') if t.strip()]
            
            # 旧格式配图
            image_desc_match = re.search(r'### 配图说明\s*\n(.*?)(?:\n###|\Z)', note_section, re.DOTALL)
            if image_desc_match:
                desc_text = image_desc_match.group(1).strip()
                desc_pattern = re.compile(r'(?:图\d+|Page\s*\d+)[：:]\s*(.+?)(?=(?:图\d+|Page\s*\d+)[：:]|\Z)', re.DOTALL)
                matches = desc_pattern.findall(desc_text)
                for match in matches:
                    cleaned = match.strip()
                    if cleaned:
                        image_descriptions.append(cleaned)
        else:
            # 尝试新格式 (### 正文 ... tags)
            # 找到 "### 正文" 或 "### 正文内容"
            content_start_match = re.search(r'### (?:正文|正文内容)\s*\n', note_section)
            if content_start_match:
                # 截取从正文开始到结尾的内容
                remaining = note_section[content_start_match.end():]
                
                # 按行处理
                lines = remaining.split('\n')
                content_lines = []
                found_tags = False
                
                for line in lines:
                    line_stripped = line.strip()
                    if not line_stripped:
                        continue
                    
                    # 遇到分隔符结束
                    if line_stripped.startswith('---'):
                        break
                        
                    # 检查是否是标签行 (以#开头, 但不是标题 ##)
                    if line_stripped.startswith('#') and not line_stripped.startswith('##'):
                        tags = [t.strip() for t in line_stripped.split('#') if t.strip()]
                        found_tags = True
                        break # 假设标签在正文最后
                    
                    content_lines.append(line)
                
                main_content = '\n'.join(content_lines).strip()
        
        return {
            "note_id": note_id,
            "title": title,
            "content": main_content,
            "tags": tags,
            "image_descriptions": image_descriptions
        }
        
        return {
            "note_id": note_id,
            "title": title,
            "content": main_content,
            "tags": tags,
            "image_descriptions": image_descriptions
        }
    
    return None

def add_to_used_notes(note_id):
    """将笔记ID添加到已使用列表"""
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{note_id}\n")

def generate_image_prompts(note_data):
    """生成图片提示词（9张图）"""
    prompts = []
    
    # 第1张：封面图
    cover_prompt = {
        "page": 1,
        "type": "cover",
        "prompt": f"Xiaohongshu vertical cover (900x1200px). Information-dense Mind Map style. Central main title '{note_data['title']}' in bold Chinese font. Background: solid beige (#F5F5DC) or pale yellow (#FFFACD). Many branches radiating out with icons and key terms. Professional, detailed, knowledge-heavy look. Hand-drawn doodle aesthetics. No photorealism. 'One sheet to understand' vibe. High density information layout.",
        "negative_prompt": "blurry, low quality, watermark, text errors, cluttered, low contrast, ugly, distorted, empty space, minimalist"
    }
    prompts.append(cover_prompt)
    
    # 根据配图说明或内容生成其余8张图
    image_descriptions = note_data.get("image_descriptions", [])
    content_lines = note_data["content"].split('\n')
    
    # 清理内容行，去除空行和emoji
    content_lines = [line.strip() for line in content_lines if line.strip() and not line.strip().startswith('✅') and not line.strip().startswith('🔥')]
    
    for i in range(8):
        page_num = i + 2
        
        # 如果有配图说明，使用配图说明
        if i < len(image_descriptions):
            desc = image_descriptions[i]
        # 否则从内容中提取
        elif i < len(content_lines):
            desc = content_lines[i]
        else:
            desc = f"{note_data['title']} - 要点 {i+1}"
        
        # 生成提示词
        page_prompt = {
            "page": page_num,
            "type": "content",
            "prompt": f"Xiaohongshu vertical infographic (900x1200px). Dense educational content. Mind map or structured diagram. Bullet points, trees, diagrams. Beige/Paper background. Clear hierarchy. Black text for high readability. Educational content: '{desc[:150]}'. Hand-drawn icons. Information-dense.",
            "negative_prompt": "blurry, low quality, watermark, text errors, cluttered, low contrast, ugly, minimalist, empty"
        }
        prompts.append(page_prompt)
    
    return prompts

def main():
    import argparse
    parser = argparse.ArgumentParser(description='自动化小红书内容发布脚本')
    parser.add_argument('--note_id', type=str, help='指定要发布的笔记ID（例如：181），不指定则随机选择')
    parser.add_argument('--min_id', type=int, help='随机选择的最小ID（包含）')
    parser.add_argument('--max_id', type=int, help='随机选择的最大ID（包含）')
    args = parser.parse_args()

    print("=" * 60)
    print("自动化小红书内容发布")
    print("=" * 60)
    
    # 1. 获取已使用和可用的笔记
    used_notes = get_used_notes()
    all_notes = get_all_available_notes()
    
    print(f"\n已使用笔记: {len(used_notes)} 篇")
    print(f"可用笔记总数: {len(all_notes)} 篇")
    
    selected_note = None
    
    if args.note_id:
        print(f"\n指定笔记ID: {args.note_id}")
        if args.note_id in all_notes:
            selected_note = args.note_id
        else:
            # 尝试在所有笔记文件中查找是否存在该ID（可能all_notes获取逻辑有误或文件未包含）
            # 这里简单做个检查，如果用户强制指定，尝试解析看看
            print(f"⚠️ 笔记 {args.note_id} 不在扫描到的可用列表中，尝试直接查找解析...")
            selected_note = args.note_id
            
        if selected_note in used_notes:
             print(f"⚠️ 注意：笔记 {selected_note} 之前已使用过")
    else:
        # 2. 找出未使用的笔记
        unused_notes = [n for n in all_notes if n not in used_notes]
        
        # 如果指定了范围，过滤范围内的笔记
        if args.min_id is not None or args.max_id is not None:
            min_id = args.min_id if args.min_id is not None else 0
            max_id = args.max_id if args.max_id is not None else 999
            
            filtered_notes = []
            for note_id in unused_notes:
                try:
                    nid = int(note_id)
                    if min_id <= nid <= max_id:
                        filtered_notes.append(note_id)
                except ValueError:
                    continue
            
            unused_notes = filtered_notes
            print(f"范围 {min_id}-{max_id} 内未使用的笔记: {len(unused_notes)} 篇")
        
        if not unused_notes:
            print("\n⚠️ 所有笔记都已使用！")
            return
        
        print(f"未使用笔记: {len(unused_notes)} 篇")
        
        # 3. 随机选择一篇
        selected_note = random.choice(unused_notes)
        print(f"\n✅ 随机选择笔记: {selected_note}")
    
    # 4. 解析笔记内容
    note_data = parse_note_content(selected_note)
    
    if not note_data:
        print(f"\n❌ 无法解析笔记 {selected_note}")
        return
    
    print(f"\n📝 笔记信息:")
    print(f"   标题: {note_data['title']}")
    print(f"   内容长度: {len(note_data['content'])} 字符")
    print(f"   话题标签: {note_data['tags']}")
    print(f"   配图说明数量: {len(note_data.get('image_descriptions', []))}")
    
    # 5. 生成图片提示词
    prompts = generate_image_prompts(note_data)
    
    # 6. 保存提示词到文件
    output_dir = os.path.join(BASE_DIR, f"note{selected_note}_images")
    os.makedirs(output_dir, exist_ok=True)
    
    prompts_file = os.path.join(BASE_DIR, f"笔记{selected_note}_提示词.md")
    with open(prompts_file, 'w', encoding='utf-8') as f:
        f.write(f"# 笔记{selected_note} - 图片生成提示词\n\n")
        f.write(f"## 笔记信息\n")
        f.write(f"- **标题**: {note_data['title']}\n")
        f.write(f"- **话题**: {' '.join(['#' + tag for tag in note_data['tags']])}\n\n")
        f.write(f"## 图片提示词\n\n")
        
        for prompt in prompts:
            f.write(f"### Page {prompt['page']} - {prompt['type'].upper()}\n\n")
            f.write(f"**Prompt:**\n```\n{prompt['prompt']}\n```\n\n")
            f.write(f"**Negative Prompt:**\n```\n{prompt['negative_prompt']}\n```\n\n")
            f.write("---\n\n")
    
    print(f"\n✅ 提示词已保存到: {prompts_file}")
    
    # 7. 输出JSON格式的提示词（供后续处理）
    output_json = {
        "note_id": selected_note,
        "note_data": note_data,
        "prompts": prompts,
        "output_dir": output_dir
    }
    
    json_file = os.path.join(BASE_DIR, f"note{selected_note}_prompts.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(output_json, f, ensure_ascii=False, indent=2)
    
    print(f"✅ JSON 数据已保存到: {json_file}")
    
    # 8. 更新使用记录
    add_to_used_notes(selected_note)
    print(f"\n✅ 已将笔记 {selected_note} 标记为已使用")
    
    print(f"\n📁 图片保存目录: {output_dir}")
    print(f"\n下一步:")
    print(f"1. 使用 AI 工具（Gemini/DALL-E）根据提示词生成 9 张图片")
    print(f"2. 将图片保存为 p1.jpg, p2.jpg, ..., p9.jpg 到目录 {output_dir}")
    print(f"3. 运行上传脚本: python upload_to_feishu.py --note_id {selected_note}")
    
    return output_json

if __name__ == "__main__":
    result = main()
