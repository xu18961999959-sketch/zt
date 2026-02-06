import os
import re
import subprocess
import argparse

def parse_p1():
    try:
        with open('p1_generated.md', 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print("Error: p1_generated.md not found.")
        return "未命名笔记", "", ""

    # Extract Title: Find the first line starting with '# ' (not '###')
    lines = content.split('\n')
    title = "未命名笔记"
    for line in lines:
        line = line.strip()
        if line.startswith('# ') and not line.startswith('##'):
             title = line[2:].strip()
             break
    
    # Extract Tags (Simple heuristic or hardcoded)
    tags = "江苏事业编,考编,体制内,上岸"

    # Extract Content
    clean_content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
    if "### 新笔记创作" in clean_content:
        clean_content = clean_content.split("### 新笔记创作")[1]
    
    clean_content = clean_content.strip()
    
    return title, clean_content, tags


def get_latest_note_id():
    # Find the most recent folder in the specific structure
    # Structure: 小红书/BloggerName/NoteIDFolder
    
    base_dir = "小红书"
    if not os.path.exists(base_dir):
        return "viral_unknown_01"

    # Get all subdirectories (Blogger names)
    bloggers = [os.path.join(base_dir, d) for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))]
    
    latest_time = 0
    latest_id = "viral_autogen_01"
    
    for blogger in bloggers:
        # Get note folders inside blogger folder
        try:
            note_folders = [os.path.join(blogger, d) for d in os.listdir(blogger) if os.path.isdir(os.path.join(blogger, d))]
            for nf in note_folders:
                mtime = os.path.getmtime(nf)
                if mtime > latest_time:
                    latest_time = mtime
                    # Extract ID from folder name (basename)
                    folder_name = os.path.basename(nf)
                    # Use first 7 characters as requested
                    latest_id = folder_name[:7]
        except Exception:
            continue
            
    return latest_id

def main():
    print("Starting automated viral note publishing...")
    title, content, tags = parse_p1()
    print(f"Title: {title}")
    
    note_id = get_latest_note_id()
    print(f"Detected Note ID from folder: {note_id}")
    
    # Check if images exist
    if not os.path.exists("output_images") or not os.listdir("output_images"):
        print("Error: output_images directory is empty or missing. Run 'node screenshot.js' first.")
        exit(1)

    cmd = [
        "python3",
        "../upload_to_feishu.py",
        "--note_id", note_id,
        "--images_dir", "output_images",
        "--title", title,
        "--content", content,
        "--tags", tags
    ]
    
    print("Executing upload command...")
    subprocess.run(cmd)

if __name__ == "__main__":
    main()
