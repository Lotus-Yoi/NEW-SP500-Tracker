import os
import requests
from dotenv import load_dotenv
import time
from datetime import datetime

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
            print(f"第{i+1}次请求出错",{e})
            time.sleep(2)

    if resp is None:
        print("获取大盘新闻失败")
        raise SystemExit(1)
    
    
    news_list = resp.json()
    print(f"共抓到{len(news_list)}条大盘新闻")

    return news_list

def filter_news(news_list):
    general_news = []
    good_media = ["reuters", "cnbc", "bloomberg"]
    cutoff_time = time.time() - 24*60*60
    BAD_WORDS = [
    "stocks to buy",      # “最值得买的股票”（典型水文）
    "should you buy",     # “你该不该买xx？”
    "price prediction",   # “股价预测”（标题党）
    "if you invested",    # “如果你10年前投了1000美元...”
    "top stocks",         # “最热几只股票”
    "millionaire",        # “百万富翁”（博眼球鸡汤）
    "billionaire",        # “亿万富翁”
    "retire",     
    "mad money",          
    "homestretch",
    "morning meeting",
    "kimberly-clark",
    "sterling falls",
    "maritime ties",
    ]
    GOOD_WORDS = [
    # 美股大盘
    "s&p", "wall street", "stocks", "market", "nasdaq", "dow",
    # 美联储与利率（对应 DFF）
    "fed", "federal reserve", "rate", "interest", "fomc",
    # 美债与美元（对应 DGS10 / DGS2 / DTWEXBGS）
    "treasury", "bond", "yield", "dollar",
    # 宏观经济大事（通胀、就业、GDP、关税、衰退）
    "inflation", "cpi", "jobs", "unemployment", "gdp", "tariff", "economy", "recession",
    # 情绪与业绩（对应 VIX 和巨头财报）
    "vix", "earnings",
    ]
    
    for news in news_list:
        
        source = news.get("source","")
        sources = source.lower()

        if sources not in good_media:
            continue

        news_time = news.get("datetime",0)

        if news_time < cutoff_time:
            continue

        news_time = datetime.fromtimestamp(news_time).strftime("%Y-%m-%d %H:%M")

        score = 0
        headline = news.get("headline", "").strip()
        title = headline.lower()

        if any(bad in title for bad in BAD_WORDS):
            continue

        score = sum(good in title for good in GOOD_WORDS)

        summary = news.get("summary","")

        general_news.append({
            "score":score,
            "time":news_time,
            "source":source,
            "headline":headline,
            "summary":summary
        })

    general_news.sort(key=lambda x : x["score"],reverse=True)

    return general_news[:15]  
    
def get_general_news():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    
    if not API_KEY:
        print("没有读取到API_KEY")
        raise SystemExit(1)
    
    news_list=fetch_general_news(API_KEY)

    print("正在筛选大盘新闻")
    general_news =filter_news(news_list)
    print(general_news)

    return general_news

if __name__ == "__main__":
    get_general_news()

