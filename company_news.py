import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timedelta

def get_mover_giants(API_KEY):
    GIANT = ["NVDA","AAPL","MSFT","AMZN","GOOGL","META","TSLA"] 
    movers =[]
    threshold=1.0
    target_company=[]
    url = "https://finnhub.io/api/v1/quote"

    for symbol in GIANT:
        params={"symbol":symbol,}
        headers =  {"X-Finnhub-Token": API_KEY}

        for i in range(3):
            try:
                resp = requests.get(url,params=params,headers=headers,timeout=30)
                resp.raise_for_status()
                break

            except requests.exceptions.RequestException as e :
                resp = None
                print(f"第{i+1}次请求出错，{e}")

            if resp is None:
                print("获取科技巨头公司新闻失败，正在退出...")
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

def filter_company_news(symbol_news):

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
        "mad money",          
        "homestretch",
        "morning meeting",
        "kimberly-clark",
        "sterling falls",
        "maritime ties",
    ]

    for data in symbol_news:
        source = data.get("source","").lower()

        if source not in GOOD_MEDIA:
            continue

        headline = data.get("headline","").lower()

        if any( word in headline for word in bad_word):
            continue
            
        score=sum(word in headline for word in good_word)

        summary = data.get("summary")
        seen.append({
            "score":score,
            "headline":headline,
            "source":source,
            "summary":summary
        })

    if len(seen) == 0:
        print("今日未筛选到权威媒体，正在从次权威媒体中筛选新闻")

        for data in symbol_news:
            source = data.get("source","").lower()

            if source not in BETTER_MEDIA:
                continue

            headline = data.get("headline","").lower()
            if any( word in headline for word in bad_word):
                continue
            
            score=sum(word in headline for word in good_word)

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
