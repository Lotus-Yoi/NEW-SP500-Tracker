import os
import requests
from dotenv import load_dotenv
import time
from datetime import datetime, timezone

def fetch_news(API_KEY):

    url =  "https://finnhub.io/api/v1/news"
    params = {
        "category": "general",
        "token": API_KEY
    }
    resp = requests.get(url,params =params,timeout=30)
    resp.raise_for_status()
    news_list = resp.json()

    print(f"一共抓到{len(news_list)}条大盘新闻")

    return news_list

def filter_news(news_list):
    result = []
    seen = set()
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
    "retire",             # “靠这几只股提前退休”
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

        for good in GOOD_WORDS:
            if  good in title :
                score += 1

        for bad in BAD_WORDS:
            if bad in title:
                score = None
                break

        if score is None:
            continue
        if title in seen:
            continue
        else:
            seen.add(title)

        result.append({
            "score":score,
            "time":news_time,
            "source":source,
            "headline":headline
        })

    result.sort(key=lambda x : x["score"],reverse=True)

    return result[:15]  

def get_mover_giants(API_KEY):
    GIANT = ["NVDA","AAPL","MSFT","AMZN","GOOGL","META","TSLA"] 
    movers =[]
    url = "https://finnhub.io/api/v1/quote"
    params={
        "symbol":"symbol",
        "token":API_KEY
    }
    resp = requests.get(url,params=params,timeout=30)
    
def main():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    
    if not API_KEY:
        print("没有读取到API_KEY")
        raise SystemExit(1)
    news_list=fetch_news(API_KEY)
    result =filter_news(news_list)
    print(result)

main()

