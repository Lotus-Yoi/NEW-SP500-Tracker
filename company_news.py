import os
import requests
from dotenv import load_dotenv
import time
from datetime import datetime, timezone,timedelta
import sys
sys.stdout.reconfigure(encoding="utf-8")

def get_mover_giants(API_KEY):

    GIANT = ["NVDA","AAPL","MSFT","AMZN","GOOGL","META","TSLA"] 
    movers =[]
    threshold=1.0
    target_company=[]
    url = "https://finnhub.io/api/v1/quote"
    for symbol in GIANT:
        params={
            "symbol":symbol,
            "token":API_KEY
        }
        resp = requests.get(url,params=params,timeout=30)
        data = resp.json()
        dp = data.get("dp")
        if dp is None:
            continue
        movers.append({
            "symbol":symbol,
            "dp":dp
        })
        if abs(dp) >= threshold:
            target_company.append(symbol)


    movers.sort(key=lambda x : abs(x["dp"]),reverse=True)

    return movers,target_company

def filter_company_news(news):
    seen = []
    GOOD_MEDIA = ["reuters", "cnbc", "bloomberg"]
    BETTER_MEDIA = ["benzinga", "yahoo"]
    good_word=[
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
    bad_word = [
        "stocks to buy",      # “最值得买的股票”（典型水文）
        "should you buy",     # “你该不该买xx？”
        "price prediction",   # “股价预测”（标题党）
        "if you invested",    # “如果你10年前投了1000美元...”
        "top stocks",         # “最热几只股票”
        "millionaire",        # “百万富翁”（博眼球鸡汤）
        "billionaire",        # “亿万富翁”
        "retire",             # “靠这几只股提前退休”
    ]

    for data in news:
        source = data.get("source","").lower()

        if source not in GOOD_MEDIA:
            continue

        score = 0
        headline = data.get("headline","").lower()
        for word in bad_word:
            if word in headline:
                score = None
                break

        if score is None:
            continue

        for word in good_word:
            if word in headline:
                score += 1

        summary = data.get("summary")
        seen.append({
            "score":score,
            "headline":headline,
            "source":source,
            "summary":summary
        })

    if len(seen) == 0:
        for data in news:
            source = data.get("source","").lower()

            if source not in BETTER_MEDIA:
                continue

            score = 0
            headline = data.get("headline","").lower()
            for word in bad_word:
                if word in headline:
                    score = None
                    break
            if score is None:
                continue
            for word in good_word:
                if word in headline:
                    score += 1

            summary = data.get("summary")
            seen.append({
                "score":score,
                "headline":headline,
                "source":source,
                "summary":summary
            })

    seen.sort(key=lambda x : x["score"],reverse=True)

    return seen[:3]

def fetch_company_news(target_company, API_KEY):
    url = "https://finnhub.io/api/v1/company-news"
    to_date = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
    company_news = {}
    for symbol in target_company:
        news=[]
        params={
            "symbol":symbol,
            "token":API_KEY,
            "from":from_date,
            "to":to_date
        }
        resp = requests.get(url,params=params,timeout=30)
        datas = resp.json()
        for data in datas:
            headline = data.get("headline","")
            source =data.get("source","")
            summary = data.get("summary","")
            news_time = data.get("datetime", 0)
            news.append({
                "symbol":symbol,
                "datetime": news_time,
                "headline":headline,
                "source":source,
                "summary":summary
            })
        company_news[symbol] = filter_company_news(news)

    return  company_news



def main():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    movers, target_company = get_mover_giants(API_KEY)
    news=fetch_company_news(target_company,API_KEY)
    print(movers)
    print(news)
 
    

main()
