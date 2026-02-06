
import os
import re
import json
import time
import requests
import base64
import subprocess
import sys

# Configuration
BASE_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书/小红书矩阵内容生成器/xiaohongshu-store-marketing/output"
SCRIPT_DIR = "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书"
API_KEY = "sk-0DPSOS4lLoGCYILjeX8NBG8ImtWEAf2Mt4gciazPybqCzxyf"
API_BASE_URL = "https://allapi.store"
MODEL = "gemini-3-pro-image-preview"

def generate_image_api(prompt, output_path):
    """Call External API to generate image"""
    url = f"{API_BASE_URL}/v1beta/models/{MODEL}:generateContent"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]}
    }
    
    # Retry logic
    requests.packages.urllib3.disable_warnings()
    for attempt in range(3):
        try:
            print(f"  Requesting API (Attempt {attempt+1})...")
            response = requests.post(url, headers=headers, json=payload, timeout=120, verify=False)
            if response.status_code != 200:
                print(f"  Error {response.status_code}: {response.text[:200]}")
                time.sleep(2)
                continue
                
            result = response.json()
            if "candidates" in result and result["candidates"]:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    for part in candidate["content"]["parts"]:
                        if "inlineData" in part:
                            image_data = part["inlineData"]["data"]
                            with open(output_path, 'wb') as f:
                                f.write(base64.b64decode(image_data))
                            print(f"  ✅ Saved to {output_path}")
                            return True
            print(f"  ❌ No image data in response")
        except Exception as e:
            print(f"  ❌ Exception: {e}")
            time.sleep(2)
            
    return False

def run_step():
    print("\n" + "="*50)
    print("🚀 Starting New Note Generation Cycle")
    print("="*50)

    # 1. Select Note and Generate Prompts
    print("👉 Step 1: Selecting Note...")
    try:
        # Run auto_publish_xhs.py
        result = subprocess.check_output(
            ["python3", "auto_publish_xhs.py"], 
            cwd=SCRIPT_DIR, 
            text=True
        )
        print(result)
        
        # Extract Note ID
        match = re.search(r"✅ 随机选择笔记:\s*(\d+)", result)
        if not match:
            # Try to find "Selected Note" or similar if text changed
            # Fallback: look for saved json file path
            match_json = re.search(r"JSON 数据已保存到:\s*(.+)", result)
            if match_json:
                json_path = match_json.group(1).strip()
                match = re.search(r"note(\d+)_prompts.json", json_path)
        
        if not match:
            print("❌ Could not determine Note ID from output.")
            return False
            
        note_id = match.group(1)
        print(f"✅ Determined Note ID: {note_id}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to run auto_publish_xhs.py: {e}")
        return False

    # 2. Read Prompts
    json_path = os.path.join(BASE_DIR, f"note{note_id}_prompts.json")
    if not os.path.exists(json_path):
        print(f"❌ Prompts content file not found: {json_path}")
        return False
        
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    prompts = data.get("prompts", [])
    output_dir = data.get("output_dir", "")
    
    if not output_dir or not os.path.exists(output_dir):
        output_dir = os.path.join(BASE_DIR, f"note{note_id}_images")
        os.makedirs(output_dir, exist_ok=True)

    # 3. Generate Images
    print(f"👉 Step 2: Generating {len(prompts)} images for Note {note_id}...")
    
    for i, p in enumerate(prompts):
        page_num = p['page']
        filename = f"p{page_num}.jpg"
        filepath = os.path.join(output_dir, filename)
        
        if os.path.exists(filepath):
            print(f"  Skipping existing {filename}")
            continue
            
        prompt_text = p['prompt']
        print(f"  🎨 Generating Page {page_num}...")
        
        success = generate_image_api(prompt_text, filepath)
        if not success:
            print(f"  ⚠️ Failed to generate {filename}, skipping...")
        
        # Rate limit
        time.sleep(2)

    # 4. Upload to Feishu
    print(f"👉 Step 3: Uploading Note {note_id} to Feishu...")
    try:
        upload_cmd = ["python3", "upload_to_feishu.py", "--note_id", str(note_id)]
        subprocess.check_call(upload_cmd, cwd=SCRIPT_DIR)
        print(f"✅ Note {note_id} cycle completed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Upload failed: {e}")
        return False

def main():
    TOTAL_NOTES = 5
    print(f"🤖 Starting Batch Process for {TOTAL_NOTES} Notes")
    print(f"🎨 Style: Dense Text / Mind Map")
    
    for i in range(TOTAL_NOTES):
        print(f"\n📢 Processing Note {i+1} of {TOTAL_NOTES}")
        success = run_step()
        if not success:
            print("⚠️ Error in this cycle, continuing to next...")
        
        if i < TOTAL_NOTES - 1:
            print("⏳ Waiting 5 seconds before next note...")
            time.sleep(5)

if __name__ == "__main__":
    main()
