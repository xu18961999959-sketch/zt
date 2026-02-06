import requests
import os
import json
import argparse
import glob
import re

# Configuration
APP_ID = "cli_a8194583bbb8901c"
APP_SECRET = "qAuu5OhB5T4R1NaJN6KMV7L53wTZFwxJ"
APP_TOKEN = "V3eTbaCGTaADyAsW4CQcp1DAnlc"
TABLE_ID = "tblOcs3ae0QyJ9Fs"
BASE_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书矩阵内容生成器/xiaohongshu-store-marketing/output"

# Note content files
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
    "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书素人矩阵种草系统/正图教育盐城校区_小红书种草方案.md",
    os.path.join(BASE_DIR, "viral_trend_notes.md"),
]

def parse_note_content(note_id):
    """Parse note title and content from markdown files."""
    if "matrix" in str(note_id):
        # Extract the numeric part for finding "📝 笔记 #1"
        try:
            num_id = int(str(note_id).split('_')[1])
            note_pattern = f"📝 笔记 #{num_id}"
        except:
             note_pattern = f"## 【笔记{note_id}】"
    else:
        note_pattern = f"## 【笔记{note_id}】"
    
    for note_file in NOTE_FILES:
        if not os.path.exists(note_file):
            continue
        
        with open(note_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if this file contains the note
        if note_pattern not in content:
            continue
        
        # Find the note section
        start_idx = content.find(note_pattern)
        
        if "matrix" in str(note_id):
             # For matrix notes, next is "📝 笔记 #..."
             next_regex = r'\n📝 笔记 #\d+'
             match_next = re.search(next_regex, content[start_idx+len(note_pattern):])
             if match_next:
                 end_idx = start_idx + len(note_pattern) + match_next.start()
             else:
                 end_idx = len(content)
        else:
            # Find the next note section or end of file
            next_note_match = re.search(r'\n## 【笔记\d{3}】', content[start_idx + len(note_pattern):])
            if next_note_match:
                end_idx = start_idx + len(note_pattern) + next_note_match.start()
            else:
                end_idx = len(content)
        
        note_section = content[start_idx:end_idx]
        
        # Extract title
        title = f"笔记{note_id}"
        if "matrix" in str(note_id):
            # Matrix Note Format
            title_match = re.search(r'【标题】\s*\n(.+)', note_section)
            if title_match:
                title = title_match.group(1).strip()
            
            # Content
            main_content = ""
            content_match = re.search(r'【正文】\s*\n(.*?)\n\n【话题标签】', note_section, re.DOTALL)
            if content_match:
                main_content = content_match.group(1).strip()
            
            # Tags
            tags = []
            tags_match = re.search(r'【话题标签】\s*\n(.+)', note_section)
            if tags_match:
                tags_str = tags_match.group(1).strip()
                tags = [t.strip() for t in tags_str.split('#') if t.strip()]
                
            return {
                "title": title,
                "content": main_content,
                "tags": tags
            }

        else:
            # Standard Note Format
            # Try old format title
            title_match = re.search(r'- \*\*标题A\*\*：(.+)', note_section)
            if not title_match:
                title_match = re.search(r'- \*\*标题B\*\*：(.+)', note_section)
            if not title_match:
                title_match = re.search(r'- \*\*标题C\*\*：(.+)', note_section)
            
            if title_match:
                title = title_match.group(1).strip()
            else:
                 # Try new format title (### 选题)
                title_match_new = re.search(r'### 选题\s*\n(.+)', note_section)
                if title_match_new:
                    title = title_match_new.group(1).strip()
            
            # Extract main content and tags
            main_content = ""
            tags = []
            
            # Try old format content
            content_match = re.search(r'### 正文内容\s*\n(.*?)\n### 配图说明', note_section, re.DOTALL)
            if content_match:
                main_content = content_match.group(1).strip()
                # Old format tags
                tags_match = re.search(r'### 话题标签\s*\n```\s*\n(.+?)\n```', note_section, re.DOTALL)
                if tags_match:
                    tags_str = tags_match.group(1).strip()
                    tags = [t.strip() for t in tags_str.split('#') if t.strip()]
            else:
                # Try new format (### 正文 ... tags)
                content_start_match = re.search(r'### (?:正文|正文内容)\s*\n', note_section)
                if content_start_match:
                    remaining = note_section[content_start_match.end():]
                    lines = remaining.split('\n')
                    content_lines = []
                    
                    for line in lines:
                        line_stripped = line.strip()
                        if not line_stripped:
                            continue
                        if line_stripped.startswith('---'):
                            break
                        if line_stripped.startswith('#') and not line_stripped.startswith('##'):
                            tags = [t.strip() for t in line_stripped.split('#') if t.strip()]
                            break
                        content_lines.append(line)
                    
                    main_content = '\n'.join(content_lines).strip()
        
            return {
                "title": title,
                "content": main_content,
                "tags": tags
            }
    
    return None

def get_tenant_access_token():
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    headers = {"Content-Type": "application/json; charset=utf-8"}
    payload = {"app_id": APP_ID, "app_secret": APP_SECRET}
    
    try:
        resp = requests.post(url, headers=headers, json=payload)
        if resp.status_code == 200 and resp.json().get("code") == 0:
            return resp.json()["tenant_access_token"]
        print(f"Error obtaining token: {resp.text}")
    except Exception as e:
        print(f"Exception obtaining token: {e}")
    return None

def main():
    parser = argparse.ArgumentParser(description="Upload images to Feishu for a specific Xiaohongshu note.")
    parser.add_argument("--note_id", required=True, help="The note ID (e.g., 004, 005)")
    parser.add_argument("--images_dir", help="Override default images directory")
    parser.add_argument("--title", help="Override note title")
    parser.add_argument("--content", help="Override note content")
    parser.add_argument("--tags", help="Override tags (comma separated)")
    args = parser.parse_args()
    
    note_id = args.note_id
    if args.images_dir:
        images_dir = args.images_dir
    else:
        images_dir = os.path.join(BASE_DIR, f"note{note_id}_images")
    
    print(f"Processing Note ID: {note_id}")
    print(f"Image Directory: {images_dir}")
    
    if not os.path.exists(images_dir):
        print(f"Error: Directory {images_dir} does not exist.")
        exit(1)

    # Find images (jpg or png)
    image_files = sorted(
        glob.glob(os.path.join(images_dir, "p*.[jp][pn]g")) + 
        glob.glob(os.path.join(images_dir, "P*.[jp][pn]g"))
    )
    
    # Filter out duplicates if any (case sensitivity)
    image_files = sorted(list(set(image_files)))

    if not image_files:
        print("No images found starting with 'p' or 'P' in directory.")
        exit(1)
        
    print(f"Found {len(image_files)} images: {[os.path.basename(f) for f in image_files]}")

    # Get Token
    access_token = get_tenant_access_token()
    if not access_token:
        exit(1)

    files_tokens = []
    
    # Upload Images
    for img_path in image_files:
        img_name = os.path.basename(img_path)
        size = os.path.getsize(img_path)
        print(f"Uploading {img_name} ({size} bytes)...")
        
        url = "https://open.feishu.cn/open-apis/drive/v1/medias/upload_all"
        headers = {"Authorization": f"Bearer {access_token}"}
        
        try:
            with open(img_path, 'rb') as f:
                files = {'file': (img_name, f)}
                data = {
                    'file_name': img_name,
                    'parent_type': 'bitable_image',
                    'parent_node': APP_TOKEN,
                    'size': str(size)
                }
                resp = requests.post(url, headers=headers, files=files, data=data)
                
                if resp.status_code == 200 and resp.json().get('code') == 0:
                    file_token = resp.json()['data']['file_token']
                    files_tokens.append({"file_token": file_token})
                    print(f"Uploaded {img_name}, token: {file_token}")
                else:
                    print(f"Failed to upload {img_name}: {resp.text}")
        except Exception as e:
            print(f"Exception uploading {img_name}: {e}")

    if not files_tokens:
        print("No images successfully uploaded.")
        exit(1)

    # Parse note content
    # Parse note content
    print(f"Parsing note content for {note_id}...")
    
    if args.title or args.content:
        # Use provided arguments
        note_data = {
            "title": args.title if args.title else f"笔记{note_id}",
            "content": args.content if args.content else "",
            "tags": [t.strip() for t in args.tags.split(',')] if args.tags else []
        }
        print("Using provided CLI arguments for note content.")
    else:
        # Fallback to parsing file
        note_data = parse_note_content(note_id)
    
    if note_data:
        print(f"Title: {note_data['title'][:50]}...")
        print(f"Content length: {len(note_data['content'])} chars")
        print(f"Tags: {note_data['tags']}")
    else:
        print(f"Warning: Could not parse note content for {note_id}")
        note_data = {"title": f"笔记{note_id}", "content": "", "tags": []}

    # Search Record
    print(f"Searching for record with '笔记ID' = {note_id}...")
    search_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/search"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    payload = {
        "filter": {
            "conjunction": "and",
            "conditions": [{"field_name": "笔记ID", "operator": "is", "value": [note_id]}]
        }
    }
    
    record_id = None
    try:
        resp = requests.post(search_url, headers=headers, json=payload)
        if resp.status_code == 200 and resp.json().get('code') == 0:
            items = resp.json().get('data', {}).get('items', [])
            if items:
                record_id = items[0]['record_id']
                print(f"Found record ID: {record_id}")
            else:
                print(f"Record {note_id} not found. Creating new record...")
                # Create new record
                create_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records"
                create_payload = {
                    "fields": {
                        "笔记ID": note_id,
                        "笔记标题": note_data["title"],
                        "笔记内容": note_data["content"],
                        "笔记话题": note_data["tags"],
                        "生成的配图(附件)": files_tokens,
                        "笔记图片链接": f"已上传 {len(files_tokens)} 张图片至附件"
                    }
                }
                create_resp = requests.post(create_url, headers=headers, json=create_payload)
                if create_resp.status_code == 200 and create_resp.json().get('code') == 0:
                    record_id = create_resp.json()['data']['record']['record_id']
                    print(f"Created new record ID: {record_id}")
                    print(f"Successfully uploaded {len(files_tokens)} images to new record!")
                    return  # Exit early since we've already added the images
                else:
                    print(f"Failed to create record: {create_resp.text}")
                    exit(1)
        else:
            print(f"Search failed: {resp.text}")
            exit(1)
    except Exception as e:
        print(f"Exception searching record: {e}")
        exit(1)

    # Update Record
    print(f"Updating record {record_id}...")
    update_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/{record_id}"
    update_payload = {
        "fields": {
            "笔记标题": note_data["title"],
            "笔记内容": note_data["content"],
            "笔记话题": note_data["tags"],
            "生成的配图(附件)": files_tokens,
            "笔记图片链接": f"已上传 {len(files_tokens)} 张图片至附件"
        }
    }
    
    try:
        resp = requests.put(update_url, headers=headers, json=update_payload)
        print(f"Update Response: {resp.text}")
    except Exception as e:
        print(f"Exception updating record: {e}")

if __name__ == "__main__":
    main()
