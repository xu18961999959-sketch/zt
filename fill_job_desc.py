#!/usr/bin/env python3
"""
自动补充 Notion 招聘信息库中的职位描述
流程：职位名称 → 搜索引擎找原始来源 → 抓取职位描述 → 写回 Notion
"""

import subprocess
import json
import re
import time
import random
import sys
import urllib.parse
import os
from bs4 import BeautifulSoup

# ===== 配置 =====
NOTION_TOKEN = os.environ.get("NOTION_TOKEN", "")
DATABASE_ID = "2e97d626-c84e-81b2-aead-d476a781d935"

# 跳过的域名（不从这些网站获取内容）
SKIP_DOMAINS = ["gongkaoleida.com", "baidu.com", "bing.com", "google.com"]

# 优先的域名（政府官网和可靠信息源优先）
PREFER_DOMAINS = [".gov.cn", ".edu.cn", "jswsrc.com.cn", "gaoxiaojob.com",
                  "chinagwy.org", "offcn.com", "etest8.com"]

# ===== HTTP 工具（用 curl 绕过 Python 3.9 的 SSL 问题）=====

def curl_get(url, timeout=20):
    """用 curl 发起 GET 请求"""
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", "--max-time", str(timeout),
             "-H", "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
             "-H", "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
             "-H", "Accept-Language: zh-CN,zh;q=0.9,en;q=0.8",
             url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return result.stdout
    except Exception as e:
        print(f"    curl GET 失败: {e}")
        return ""


def curl_post_json(url, headers_dict, payload):
    """用 curl 发起 POST JSON 请求"""
    cmd = ["curl", "-s", "-X", "POST", "--max-time", "15", url]
    for k, v in headers_dict.items():
        cmd.extend(["-H", f"{k}: {v}"])
    cmd.extend(["-d", json.dumps(payload, ensure_ascii=False)])
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return result.stdout
    except Exception as e:
        print(f"    curl POST 失败: {e}")
        return ""


def curl_patch_json(url, headers_dict, payload):
    """用 curl 发起 PATCH JSON 请求"""
    cmd = ["curl", "-s", "-X", "PATCH", "--max-time", "15", url]
    for k, v in headers_dict.items():
        cmd.extend(["-H", f"{k}: {v}"])
    cmd.extend(["-d", json.dumps(payload, ensure_ascii=False)])
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return result.stdout
    except Exception as e:
        print(f"    curl PATCH 失败: {e}")
        return ""


# ===== Notion API =====

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json; charset=utf-8",
    "Notion-Version": "2022-06-28"
}


def notion_query_all():
    """读取 Notion 数据库全部记录（自动分页）"""
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    all_pages = []
    has_more = True
    cursor = None

    while has_more:
        payload = {"page_size": 100}
        if cursor:
            payload["start_cursor"] = cursor

        resp_text = curl_post_json(url, NOTION_HEADERS, payload)
        if not resp_text:
            break

        try:
            data = json.loads(resp_text, strict=False)
        except json.JSONDecodeError:
            print("  Notion API 返回格式异常")
            break

        if data.get("object") == "error":
            print(f"  Notion API 错误: {data.get('message')}")
            break

        all_pages.extend(data.get("results", []))
        has_more = data.get("has_more", False)
        cursor = data.get("next_cursor")

    return all_pages


def notion_update_page(page_id, fields_dict):
    """更新 Notion 页面属性"""
    url = f"https://api.notion.com/v1/pages/{page_id}"

    # 构建 properties
    properties = {}
    for field_name, value in fields_dict.items():
        # rich_text 类型，需要拆分为 2000 字符以内的块
        blocks = []
        text = str(value)
        for i in range(0, len(text), 2000):
            blocks.append({"type": "text", "text": {"content": text[i:i+2000]}})
        properties[field_name] = {"rich_text": blocks}

    payload = {"properties": properties}
    resp_text = curl_patch_json(url, NOTION_HEADERS, payload)

    if not resp_text:
        return False

    try:
        data = json.loads(resp_text, strict=False)
        return data.get("object") == "page"
    except:
        return False


# ===== 搜索引擎 =====

def search_duckduckgo(query):
    """用 DuckDuckGo HTML 版搜索（无需 API key）"""
    encoded_q = urllib.parse.quote(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded_q}&kl=cn-zh"
    html = curl_get(url, timeout=15)

    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    results = []

    for item in soup.select(".result__a"):
        href = item.get("href", "")
        # DuckDuckGo 的链接可能是重定向
        if "uddg=" in href:
            match = re.search(r'uddg=([^&]+)', href)
            if match:
                href = urllib.parse.unquote(match.group(1))
        if href.startswith("http"):
            results.append(href)

    return results


def search_bing(query):
    """用 Bing 搜索"""
    encoded_q = urllib.parse.quote(query)
    url = f"https://www.bing.com/search?q={encoded_q}&cc=cn"
    html = curl_get(url, timeout=15)

    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    results = []

    for a_tag in soup.select("li.b_algo h2 a"):
        href = a_tag.get("href", "")
        if href.startswith("http"):
            results.append(href)

    return results


def find_original_source(title):
    """搜索职位名称，找到原始公告的 URL"""
    # 构造搜索词：标题 + 排除公考雷达
    query = f"{title} -site:gongkaoleida.com"

    # 先试 Bing
    urls = search_bing(query)
    if not urls:
        # 回退到 DuckDuckGo
        urls = search_duckduckgo(title)

    # 过滤掉不需要的域名
    filtered = []
    for u in urls:
        skip = False
        for d in SKIP_DOMAINS:
            if d in u:
                skip = True
                break
        if not skip:
            filtered.append(u)

    if not filtered:
        return filtered

    # 优先排序：政府/教育网站排前面
    preferred = []
    others = []
    for u in filtered:
        is_preferred = False
        for d in PREFER_DOMAINS:
            if d in u:
                is_preferred = True
                break
        if is_preferred:
            preferred.append(u)
        else:
            others.append(u)

    return preferred + others


# ===== 内容抓取 =====

def extract_job_description(url):
    """从原始公告页面提取职位描述"""
    html = curl_get(url, timeout=20)

    if not html or len(html) < 200:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # 移除无关元素
    for tag in soup(["script", "style", "nav", "header", "footer",
                     "aside", "form", "iframe"]):
        tag.decompose()

    # 尝试常见的正文区域选择器
    content_selectors = [
        "article",
        ".article-content", ".article-body", ".article_content",
        ".content", ".main-content", "#content",
        ".post-body", ".post-content", ".entry-content",
        ".detail-content", ".detail_content",
        ".news-content", ".news_content",
        ".TRS_Editor",  # 政府网站常用
        ".Custom_UnifyContentModedown",  # 政府网站
        ".pages_content", ".wp_articlecontent",
        "div.con", "div.text",  # 常见简写
    ]

    content_elem = None
    for selector in content_selectors:
        content_elem = soup.select_one(selector)
        if content_elem and len(content_elem.get_text(strip=True)) > 100:
            break
        content_elem = None

    # 如果常规选择器没找到，尝试找最长的 <div>
    if not content_elem:
        divs = soup.find_all("div")
        if divs:
            longest = max(divs, key=lambda d: len(d.get_text(strip=True)))
            if len(longest.get_text(strip=True)) > 200:
                content_elem = longest

    if not content_elem:
        # 最后用 body
        content_elem = soup.find("body")

    if not content_elem:
        return None

    # 提取文本
    text = content_elem.get_text(separator="\n", strip=True)

    # 清理：去除多余空行，保留结构
    lines = []
    for line in text.split("\n"):
        line = line.strip()
        if line:
            lines.append(line)

    text = "\n".join(lines)

    # 截断（Notion rich_text 总长度有限）
    if len(text) > 4000:
        text = text[:4000] + "\n\n...(内容过长已截断)"

    # 内容太短，可能没抓到有用内容
    if len(text) < 50:
        return None

    return text


# ===== 主流程 =====

def main():
    print("=" * 60)
    print("自动补充 Notion 招聘信息库 - 职位描述")
    print("=" * 60)

    # 1. 读取 Notion 数据库
    print("\n[1] 读取 Notion 数据库...")
    pages = notion_query_all()
    print(f"    共 {len(pages)} 条记录")

    # 2. 找出需要补充描述的记录
    to_update = []
    for p in pages:
        props = p["properties"]
        title = "".join([t["plain_text"] for t in props.get("职位名称", {}).get("title", [])])
        desc = "".join([t["plain_text"] for t in props.get("职位描述", {}).get("rich_text", [])])

        if title and (not desc.strip() or desc.strip() == "详见原文链接"):
            to_update.append({
                "page_id": p["id"],
                "title": title,
            })

    print(f"    需要补充描述: {len(to_update)} 条")

    if not to_update:
        print("\n所有记录都已有描述，无需更新。")
        return

    # 3. 逐条处理
    print(f"\n[2] 开始搜索并补充...")
    success = 0
    failed = 0

    for i, item in enumerate(to_update):
        print(f"\n--- [{i+1}/{len(to_update)}] {item['title'][:60]} ---")

        # 搜索原始来源
        print("    搜索原始来源...")
        urls = find_original_source(item["title"])

        if not urls:
            print("    未找到原始来源")
            failed += 1
            continue

        print(f"    找到 {len(urls)} 个候选来源")

        # 尝试抓取职位描述
        description = None
        source_url = None
        for url in urls[:3]:  # 最多尝试 3 个
            print(f"    尝试: {url[:80]}...")
            description = extract_job_description(url)
            if description and len(description) > 80:
                source_url = url
                break
            time.sleep(1)

        if not description:
            print("    无法提取职位描述")
            failed += 1
            continue

        # 更新 Notion
        print(f"    提取到 {len(description)} 字，正在更新 Notion...")
        ok = notion_update_page(item["page_id"], {"职位描述": description})

        if ok:
            print(f"    已更新")
            success += 1
        else:
            print(f"    Notion 更新失败")
            failed += 1

        # 防止请求过快
        delay = random.uniform(2, 5)
        print(f"    等待 {delay:.1f}s...")
        time.sleep(delay)

    # 4. 总结
    print(f"\n{'=' * 60}")
    print(f"完成! 成功: {success}, 失败: {failed}, 总计: {len(to_update)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
