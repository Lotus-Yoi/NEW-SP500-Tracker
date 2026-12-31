import os
import requests
from dotenv import load_dotenv
import time
from fetchers.news_utils import filter_news

def fetch_general_news(API_KEY):
    print("开始获取大盘新闻")

    url =  "https://finnhub.io/api/v1/news"
    params = {"category": "general",}
    headers = {"X-Finnhub-Token": API_KEY}

    for i in range(3):

        try:
            resp = requests.get(url,params =params,headers=headers,timeout=30)
            resp.raise_for_status()
            break

        except requests.exceptions.RequestException as e :
            resp = None
            print(f"第{i+1}次请求出错,{e}")
            time.sleep(2)

    if resp is None:
        print("获取大盘新闻失败")
        raise SystemExit(1)
    
    
    news_list = resp.json()
    print(f"共抓到{len(news_list)}条大盘新闻")

    return news_list

def filter_general_news(news_list):
    good_media = ["reuters", "cnbc", "bloomberg"]

    result = filter_news(news_list,good_media,15)
    
    return  result
    
def get_general_news():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    
    if not API_KEY:
        print("没有读取到API_KEY")
        raise SystemExit(1)
    
    news_list=fetch_general_news(API_KEY)

    print("正在筛选大盘新闻")
    general_news =filter_general_news(news_list)
    print(general_news)

    return general_news

if __name__ == "__main__":
    get_general_news()

