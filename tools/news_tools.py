import requests
import xml.etree.ElementTree as ET
import time


def search_news(query,days=2,limit=10):
    print(f"[工具] 正在搜索新闻: {query} (近{days}天)")
    url = "https://news.google.com/rss/search"
    params = {
        "q": f"{query} when:{days}d",
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    }
    headers = {"User-Agent": "Mozilla/5.0"}

    resp = None
    for i in range(3):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=30)
            resp.raise_for_status()
            break
        except requests.exceptions.RequestException as e:
            print(f"第{i+1}次获取新闻失败，{e}")
            resp = None
            time.sleep(2)

    if resp is None:
        return "获取新闻失败（网络超时或服务不可用），请暂时跳过新闻搜索，基于已有信息分析。"
    
    try:
        root = ET.fromstring(resp.text)
    except ET.ParseError as e:
        return f"解析新闻 XML 失败：{e}"
    items = root.findall(".//item")
    if not items:
        return f"近{days}天未搜到与 '{query}' 相关的新闻，建议精简为 2~3 个英文关键词或增大 days 重试。"
    result = ""
    i = 1
    for item in items[:limit]:
        title = item.findtext("title","")
        pub_date = item.findtext("pubDate", "")
        source = item.findtext("source","")
        result += f"[{i} ({pub_date})[{source}]<{title}>]\n"
        i += 1

    return result

print(search_news("NVDA stock") )



