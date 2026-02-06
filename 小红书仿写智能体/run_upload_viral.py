import os
import re
import subprocess

def parse_p1():
    with open('p1_generated.md', 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract Title: Find the first line starting with '# ' (not '###')
    # Use multiline mode to find '# Title' at start of line
    # Skip ### headers which are usually "### 原笔记分析" or "### 新笔记创作"
    
    lines = content.split('\n')
    title = "未命名笔记"
    for line in lines:
        line = line.strip()
        if line.startswith('# ') and not line.startswith('##'):
             title = line[2:].strip()
             break
    
    # Extract Tags (Simple heuristic or hardcoded)
    tags = "江苏事业编,考编,体制内,上岸"

    # Extract Content for the body
    # We'll just take the whole "新笔记创作" section or everything after the title
    # To keep it clean, let's remove the HTML comments
    clean_content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
    # Remove the first analysis part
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
    title, content, tags = parse_p1()
    print(f"Title: {title}")
    
    note_id = get_latest_note_id()
    print(f"Detected Note ID from folder: {note_id}")
    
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
