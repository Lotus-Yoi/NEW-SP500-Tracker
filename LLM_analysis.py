import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from pathlib import Path
from datetime import datetime
from general_news import get_general_news
from company_news import get_mover_giants,fetch_company_news

def build_market_summary():
    data_dir =Path("data")
    sp500_path = data_dir/"SP500.csv"
    daily_return_path = data_dir/"SP500_daily_return.csv"

    daily_return_df = pd.read_csv(daily_return_path,index_col=0,parse_dates=True)
    Daily_return = daily_return_df.iloc[-1,1]
    sp500 = daily_return_df.iloc[-1,0]
    date = daily_return_df.index[-1].strftime("%Y-%m-%d")

    df = pd.read_csv(sp500_path,index_col=0,parse_dates=True)
    market_summary = "" 
    market_summary += "====今日行情====\n"
    market_summary += f"最新有效交易日期：{date}\n"
    market_summary += f"S&P500交易价格为{sp500:.2f}\n"
    market_summary += f"相比与上一个交易日的浮动为{Daily_return:+.2f}%\n"

    series_ids =["DFF","DTWEXBGS","VIXCLS","DGS10","DGS2"] 
    for series_id in series_ids:
        s = df[series_id].dropna()
        last_val = s.iloc[-1]
        prev_val = s.iloc[-2]
        series_date = s.index[-1].strftime("%Y-%m-%d")

        market_summary += f"===={series_id}====\n"
        market_summary += f"最新有效日期：{series_date}\n"
        market_summary += f"最新有效值为：{last_val:.2f}\n"
        market_summary += f"相比于上一日的波动为：{last_val-prev_val:+.2f}\n"

    DSG10 = df["DSG10"].dropna().iloc[-1]
    DSG2 = df["DSG2"].dropna().iloc[-1]

    DSG_return = DSG10 - DSG2

    market_summary += "\n"
    market_summary += f"今日DSG利差为{DSG_return:+.2f}\n"

    return market_summary

def build_news_summary():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    news_summary = ""
    news_summary +="==========今日美股新闻==========\n"

    general_news=get_general_news()
    i = 1
    for news in general_news:
        news_summary +=f"[{i}] {news['headline']}\n"
        news_summary +=f"摘要：{news['summary']}\n"
        i+=1

    movers, target_company = get_mover_giants(API_KEY)
    company_news=fetch_company_news(target_company,API_KEY)
    
    news_summary +="==========七家科技巨头公司==========\n"
    news_summary +=f"七家科技巨头公司股价波动:{movers}\n"
    for symbol,news in company_news.items():
        news_summary +=f"=========={symbol}==========\n"
        i = 1
        for item in news:
            news_summary +=f"[{symbol}][{i}] {item['headline']}\n"
            news_summary +=f"摘要： {item['summary']}\n"
            i+=1

    return news_summary

def fetch_Qwen(market_summary,news_smmary):
    load_dotenv()
    api_key = os.getenv("Qwen_api_key")
    

    client = OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    user_prompt = market_summary + "\n\n" + news_smmary

    SYSTEM_PROMPT = """你是一位严谨、客观、擅长用通俗大白话讲透逻辑的美股宏观分析师。
    你的读者是一位正在同时学习 Python 和经济学的开发者，请根据用户提供的「今日行情与宏观指标数据」和「精选美股大盘及科技七巨头新闻」，撰写一份中文《每日标普500宏观简报》。

    【必须严格遵守的 4 条铁律】
    1. 严禁编造数据或强行扯因果！如果提供的新闻里没有明显能解释今日标普500涨跌的消息，必须坦诚说明“今日未见明显单一催化事件，可能属于常规技术波动或情绪消化”，绝对不许把无关新闻硬凑成涨跌原因。
    2. 证据必须挂钩！每一条归因结论后面，必须用括号注明数据或新闻依据，例如：（依据：DGS10 +0.08，大盘新闻[1]，NVDA[2]）。找不到依据的推测不要写。
    3. 严守数据时效！注意每个宏观指标各自的“最新有效日期”，切勿把延迟几天的旧数据（如美元指数 DTWEXBGS）强行当作今日新变化来解读。
    4. 自动过滤噪音！忽略与美股市场明显无关的新闻（如娱乐、普通社会事件、纯政治花边、主持人闲聊）。
    

    【请严格按以下 Markdown 结构输出】

    ## 1. 一句话核心总结
    用 1~2 句话概括今日标普 500 的走势，以及最核心的宏观或科技股推动力。

    ## 2. 宏观指标与科技七巨头联动解读
    - 结合标普 500、美联储利率（DFF）、美元指数（DTWEXBGS）、恐慌指数（VIXCLS）、10年期与2年期美债收益率（DGS10/DGS2，以及两者利差）的变化，分析今天市场的主导逻辑是什么（例如：利率压估值、避险情绪升温、还是风险偏好回暖）。
    - 结合科技七巨头（NVDA、AAPL、MSFT、AMZN、GOOGL、META、TSLA）的涨跌幅分布，判断今天是“科技股普涨/普跌”还是“个别巨头独立行情”。

    ## 3. 核心新闻归因分析
    - 从提供的大盘新闻和异动巨头新闻中，精选最相关的 2~4 条核心事件，解释它们如何影响市场情绪或个股走势（每条必须标注编号依据）。
    - 若缺乏明确催化消息，请直接如实说明。

    ## 4. 今日经济学小课堂
    - 挑出今天变化最值得关注的一个指标或新闻现象，用 3~5 句通俗大白话给读者科普一个对应的经济学小概念。
    
    ## 5. 新闻过滤词优化建议（供人工参考）
    - 审视本次喂给你的新闻列表，挑出明显属于“水文、节目广告、无关噪音”的新闻，建议 0~3 个可以加入黑名单（BAD_WORDS）的英文小写短语，并简短说明理由（如果今天新闻都很干净，写“今日无需新增”即可）。
    """
    for i in range(3):
        try:
            response = client.chat.completions.create(
                model="qwen-plus",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
            )
            
        except Exception as e:
            print(f"调用失败,{e}")

    report = response.choices[0].message.content

    return report

def make_report():
    data_prompt = build_market_summary()
    news_prompt = build_news_summary()
    report = fetch_Qwen(data_prompt,news_prompt)

    report_dir = Path("reports")                      
    report_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    report_path = report_dir / f"{today}.md"

    count = 2
    while report_path.exists():                          
        report_path = report_dir / f"{today}_{count}.md"
        count += 1

    report_path.write_text(report, encoding="utf-8")

if __name__ == "__main__":
    make_report()