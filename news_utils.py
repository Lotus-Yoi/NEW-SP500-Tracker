import re
import time
from datetime import datetime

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
def has_word(word,text):
    return bool(re.search(rf"\b{re.escape(word)}\b",text))

def filter_news(news_list,media_list,limit,max_hours=24):
    result = []
    cutoff_time = time.time() - max_hours*60*60
    for news in news_list:

        source = news.get("source","")
        if source.lower() not in media_list:
            continue

        post_time = news.get("datetime",0)
        if post_time < cutoff_time:
            continue
        post_time = datetime.fromtimestamp(post_time).strftime("%Y-%m-%d")

        headline = news.get("headline","").strip()
        headline_lower = headline.lower()
        if any(has_word(word,headline_lower) for word in bad_word):
            continue

        score = sum(has_word(word,headline_lower) for word in good_word)

        summary = news.get("summary","")

        result.append({
            "score":score,
            "source":source,
            "post_time":post_time,
            "headline":headline,
            "summary":summary
        })

    result.sort(key = lambda x : x["score"],reverse=True)

    return result[:limit]

if __name__ == "__main__":
    filter_news()



        




    