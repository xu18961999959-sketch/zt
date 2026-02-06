import requests
import json

# Configuration from upload_to_feishu.py
APP_ID = "cli_a8194583bbb8901c"
APP_SECRET = "qAuu5OhB5T4R1NaJN6KMV7L53wTZFwxJ"
BASE_TOKEN = "AMWnbQ5ueaBrZCsrNjPcBkt3nTh" # From user URL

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

def list_tables(access_token):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{BASE_TOKEN}/tables"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200 and resp.json().get("code") == 0:
            items = resp.json().get("data", {}).get("items", [])
            return items
        else:
            print(f"Error listing tables: {resp.text}")
    except Exception as e:
        print(f"Exception listing tables: {e}")
    return []

def get_records(access_token, table_id):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{BASE_TOKEN}/tables/{table_id}/records"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"page_size": 100} # Get up to 100 records
    
    try:
        resp = requests.get(url, headers=headers, params=params)
        if resp.status_code == 200 and resp.json().get("code") == 0:
            items = resp.json().get("data", {}).get("items", [])
            return items
        else:
            print(f"Error getting records: {resp.text}")
    except Exception as e:
        print(f"Exception getting records: {e}")
    return []

def analyze_records(records):
    print(f"\nAnalyzing {len(records)} records...\n")
    
    if not records:
        print("No records found.")
        return

    # Define metric fields
    like_key = '点赞量'
    collect_key = '收藏量'
    comment_key = '评论量'
    title_key = '笔记标题'
    
    analyzed_data = []
    
    for r in records:
        fields = r['fields']
        title = fields.get(title_key, "Untitled")
        
        try:
            likes = int(fields.get(like_key, 0))
        except:
            likes = 0
            
        try:
            collects = int(fields.get(collect_key, 0))
        except:
            collects = 0
            
        try:
            comments = int(fields.get(comment_key, 0))
        except:
            comments = 0
        
        # Engagement Score = Likes + Collections + Comments
        score = likes + collects + comments
        
        analyzed_data.append({
            "title": title,
            "likes": likes,
            "collects": collects,
            "comments": comments,
            "score": score
        })
        
    # Sort by Score descending
    analyzed_data.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"{'Title':<40} | {'Likes':<6} | {'Coll':<6} | {'Comm':<6} | {'Score'}")
    print("-" * 80)
    
    for item in analyzed_data:
        title_display = item['title'][:38] + ".." if len(item['title']) > 38 else item['title']
        print(f"{title_display:<40} | {item['likes']:<6} | {item['collects']:<6} | {item['comments']:<6} | {item['score']}")

    print("\n--- Insights ---")
    if analyzed_data:
        top_note = analyzed_data[0]
        print(f"🔥 Most Viral Note: {top_note['title']}")
        print(f"   Metrics: {top_note['likes']} Likes, {top_note['collects']} Collects")


def main():
    token = get_tenant_access_token()
    if not token:
        return
        
    tables = list_tables(token)
    if not tables:
        print("No tables found in this Base.")
        return
        
    print(f"Found {len(tables)} tables:")
    for t in tables:
        print(f"- {t['name']} (ID: {t['table_id']})")
    
    # Analyze the first table by default
    target_table = tables[0]
    print(f"\nAnalyzing table: {target_table['name']}")
    
    records = get_records(token, target_table['table_id'])
    analyze_records(records)

if __name__ == "__main__":
    main()
