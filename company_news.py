import os
import re
import requests
from dotenv import load_dotenv
import time
from datetime import datetime, timedelta
from news_utils import filter_news

def get_mover_giants(API_KEY):
    GIANT = ["NVDA","AAPL","MSFT","AMZN","GOOGL","META","TSLA"] 
    movers =[]
    threshold=1.0
    target_company=[]
    url = "https://finnhub.io/api/v1/quote"

    for symbol in GIANT:
        params={"symbol":symbol,}
        headers =  {"X-Finnhub-Token": API_KEY}
        resp = None
        for i in range(3):
            try:
                resp = requests.get(url,params=params,headers=headers,timeout=30)
                resp.raise_for_status()
                break

            except requests.exceptions.RequestException as e :
                resp = None
                print(f"第{i+1}次请求出错，{e}")
                time.sleep(2)

        if resp is None:
            print("获取科技巨头公司今日股价行情失败，正在退出...")
            raise SystemExit(1)
        
        company_news = resp.json()
        dp = company_news.get("dp")
        if dp is None:
            continue

        movers.append({
            "symbol":symbol,
            "dp":dp
        })

        if abs(dp) >= threshold:
            target_company.append(symbol)


    movers.sort(key=lambda x : abs(x["dp"]),reverse=True)

    print("正在打印今日科技巨头公司股价变动...\n")
    print(f"{movers}\n")
    print(f"今日变化幅度较大的公司有：{target_company}")

    return movers,target_company

def has_word(word,text):
    return bool(re.search(rf"\b{re.escape(word)}\b",text))

def filter_company_news(symbol_news):
    GOOD_MEDIA = ["reuters", "cnbc", "bloomberg"]
    BETTER_MEDIA = ["benzinga", "yahoo"]

    result = filter_news(symbol_news,GOOD_MEDIA,3)

    if len(result) == 0:
        print("今日未筛选到权威媒体，正在从次权威媒体中筛选新闻")

    result = filter_news(symbol_news,BETTER_MEDIA,3)

    return result

def fetch_company_news(target_company, API_KEY):
    print(f"正在获取今日新闻")

    url = "https://finnhub.io/api/v1/company-news"
    to_date = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
    company_news = {}

    for symbol in target_company:
        news=[]

        params={
            "symbol":symbol,
            "from":from_date,
            "to":to_date
        }
        headers =  {"X-Finnhub-Token": API_KEY}

        for i in range(3):

            try:
                resp = requests.get(url,params=params,headers=headers,timeout=30)
                resp.raise_for_status()
                break

            except requests.exceptions.RequestException as e :
                resp = None
                print(f"第{i+1}次获取{symbol}新闻失败,{e}")

            if resp is None:
                print("获取科技巨头公司新闻失败，正在退出...")
                raise SystemExit(1)
        
        news_list = resp.json()

        symbol_news = []

        for news in news_list:

            headline = news.get("headline","")
            source =news.get("source","")
            summary = news.get("summary","")
            news_time = news.get("datetime", 0)


            symbol_news.append({
                "symbol":symbol,
                "datetime": news_time,
                "headline":headline,
                "source":source,
                "summary":summary
            })

        print(f"正在筛选{symbol}新闻")
        company_news[symbol] = filter_company_news(symbol_news)

    return  company_news

def get_company_news():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")

    movers, target_company = get_mover_giants(API_KEY)

    news=fetch_company_news(target_company,API_KEY)

    print(news)

    return movers,news
 
    

if __name__ == "__main__":
    get_company_news()
