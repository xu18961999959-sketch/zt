import requests
import json

APP_ID = "cli_a8194583bbb8901c"
APP_SECRET = "qAuu5OhB5T4R1NaJN6KMV7L53wTZFwxJ"
APP_TOKEN = "V3eTbaCGTaADyAsW4CQcp1DAnlc"
TABLE_ID = "tblOcs3ae0QyJ9Fs"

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

def get_records(access_token):
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"page_size": 100}
    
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

def main():
    token = get_tenant_access_token()
    if not token:
        return
        
    print(f"Checking records in Table: {TABLE_ID}")
    records = get_records(token)
    
    print(f"Found {len(records)} records:\n")
    print(f"{'Note ID':<15} | {'Title'}")
    print("-" * 60)
    
    for r in records:
        fields = r['fields']
        note_id = fields.get('笔记ID', 'N/A')
        title = fields.get('笔记标题', 'Untitled')
        if isinstance(note_id, list):
             note_id = str(note_id) # Sometimes it's a list? No, usually text.
        print(f"{str(note_id):<15} | {title}")

if __name__ == "__main__":
    main()
