#!/usr/bin/env python3
"""
自动化小红书矩阵笔记发布脚本
功能：
1. 从矩阵种草方案中随机选择一篇未使用笔记
2. 解析笔记内容（适配方案中的格式）
3. 生成简约图文风格的提示词
4. 输出供后续生成使用
"""

import os
import re
import json
import random
import argparse

BASE_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书"
OUTPUT_DIR = os.path.join(BASE_DIR, "小红书矩阵内容生成器/xiaohongshu-store-marketing/output")
SOURCE_FILE = os.path.join(BASE_DIR, "小红书素人矩阵种草系统/正图教育盐城校区_小红书种草方案.md")
LOG_FILE = os.path.join(OUTPUT_DIR, "used_matrix_notes.txt")

def get_used_notes():
    """读取已使用的笔记ID"""
    if not os.path.exists(LOG_FILE):
        return set()
    
    with open(LOG_FILE, 'r', encoding='utf-8') as f:
        content = f.read().strip()
        if not content:
            return set()
        return set(content.split('\n'))

def add_to_used_notes(note_id):
    """将笔记ID添加到已使用列表"""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{note_id}\n")

def get_all_notes():
    """从源文件获取所有可用笔记ID"""
    if not os.path.exists(SOURCE_FILE):
        print(f"❌ 错误：找不到源文件 {SOURCE_FILE}")
        return []

    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 匹配 "📝 笔记 #1" 格式
    matches = re.findall(r'📝 笔记 #(\d+)', content)
    # 格式化为3位ID，如 matrix_001
    return [f"matrix_{int(m):03d}" for m in matches]

def parse_note_content(note_id_full):
    """解析笔记内容"""
    # 提取数字ID
    num_id = int(note_id_full.split('_')[1])
    
    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定位笔记区块
    start_marker = f"📝 笔记 #{num_id}"
    start_idx = content.find(start_marker)
    
    if start_idx == -1:
        return None
        
    # 寻找下一个笔记或结束
    next_marker_regex = r'📝 笔记 #\d+'
    remainder = content[start_idx + len(start_marker):]
    next_match = re.search(next_marker_regex, remainder)
    
    if next_match:
        section = remainder[:next_match.start()]
    else:
        section = remainder
    
    # 解析字段
    data = {"note_id": note_id_full}
    
    # 标题
    title_match = re.search(r'【标题】\s*\n(.+)', section)
    data['title'] = title_match.group(1).strip() if title_match else f"笔记{num_id}"
    
    # 正文
    content_match = re.search(r'【正文】\s*\n(.*?)\n\n【话题标签】', section, re.DOTALL)
    data['content'] = content_match.group(1).strip() if content_match else ""
    
    # 标签
    tags_match = re.search(r'【话题标签】\s*\n(.+)', section)
    if tags_match:
        tags_raw = tags_match.group(1).strip()
        data['tags'] = [t.strip() for t in tags_raw.split('#') if t.strip()]
    else:
        data['tags'] = []
    
    # 提取人设（用于决定风格）
    persona_match = re.search(r'• 人设：(.+)', section)
    data['persona'] = persona_match.group(1).strip() if persona_match else "通用"

    return data

def generate_prompts(note_data):
    """生成日签/备忘录风格提示词"""
    prompts = []
    title = note_data['title']
    content_lines = [l for l in note_data['content'].split('\n') if l.strip()]
    
    # 1. 封面：真实学习场景 POV
    prompts.append({
        "page": 1,
        "type": "cover",
        "prompt": f"Real life photography, POV shot of a messy but hardworking student's desk. Cluttered with open civil service exam textbooks, stack of papers, highlighters, black pens, and a cup of coffee. Warm cozy ambient lighting, authentic study vlog atmosphere. No digital art, no vector. Center Text overlay in large black bold font: '{title}'.",
        "negative_prompt": "digital art, vector, 3d render, clean, empty, minimalism, cartoon, drawing"
    })
    
    # 2. 正文页：备忘录截图风格
    # 将内容分成最多8页
    chunk_size = max(1, len(content_lines) // 7)
    chunks = []
    current_chunk = []
    
    for line in content_lines:
        current_chunk.append(line)
        if len(current_chunk) >= chunk_size:
            chunks.append("\n".join(current_chunk))
            current_chunk = []
    if current_chunk:
        chunks.append("\n".join(current_chunk))
        
    # 限制最多8页正文
    chunks = chunks[:8]
    
    for i, text in enumerate(chunks):
        page_num = i + 2
        prompts.append({
            "page": page_num,
            "type": "content",
            "prompt": f"A vertical screenshot of the Apple Notes app (iOS). Clean white/yellowish textured background. Top header included. The body text is organized in a list format, black distinct Chinese characters, authentic mobile interface. The content is about civil service exam preparation. Main text content: '{text[:100]}...'. High quality UI design, sharp text.",
            "negative_prompt": "blur, distorted, low quality, dark, neon, complex background"
        })
        
    return prompts

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--note_id", help="指定笔记ID (如 matrix_001)")
    args = parser.parse_args()
    
    print("="*50)
    print("  小红书矩阵笔记发布 - 准备阶段")
    print("="*50)

    # 1. 选择笔记
    used = get_used_notes()
    all_notes = get_all_notes()
    
    if args.note_id:
        if args.note_id not in all_notes:
            print(f"⚠️ 指定ID {args.note_id} 不在源文件中")
            # 尝试继续，也许ID格式有误
        selected_id = args.note_id
    else:
        unused = [n for n in all_notes if n not in used]
        if not unused:
            print("❌ 没有可用笔记了！")
            return
        selected_id = random.choice(unused)
        
    print(f"✅ 选中笔记: {selected_id}")
    if selected_id in used:
        print("⚠️ 注意: 此笔记已标记为使用过")

    # 2. 解析内容
    data = parse_note_content(selected_id)
    if not data:
        print("❌ 解析失败")
        return
        
    print(f"   标题: {data['title']}")
    print(f"   人设: {data['persona']}")
    print(f"   字数: {len(data['content'])}")
    
    # 3. 生成提示词
    prompts = generate_prompts(data)
    
    # 4. 保存结果
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # JSON for automation
    json_path = os.path.join(OUTPUT_DIR, f"note{selected_id}_prompts.json")
    output_data = {
        "note_id": selected_id,
        "note_data": data,
        "prompts": prompts,
        "output_dir": os.path.join(OUTPUT_DIR, f"note{selected_id}_images")
    }
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
        
    # Markdown for view
    md_path = os.path.join(OUTPUT_DIR, f"note{selected_id}_prompts.md")
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(f"# 笔记 {selected_id} 提示词\n\n")
        f.write(f"标题: {data['title']}\n")
        f.write(f"人设: {data['persona']}\n\n")
        for p in prompts:
            f.write(f"### Page {p['page']}\n")
            f.write(f"```\n{p['prompt']}\n```\n\n")

    print(f"✅ 提示词已保存: {json_path}")
    
    # 5. 标记使用
    add_to_used_notes(selected_id)
    print("✅ 已更新使用记录")
    
    return selected_id

if __name__ == "__main__":
    main()
