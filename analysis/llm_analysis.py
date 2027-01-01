import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
from fetchers.general_news import get_general_news
from fetchers.company_news import get_mover_giants,fetch_company_news
import re


def build_market_summary(market_df,return_df):
    date = return_df.index[-1].strftime("%Y-%m-%d")
    sp500 = return_df["SP500"].iloc[-1]
    Daily_return = return_df["Daily_return"].iloc[-1]
    recent_df = return_df.dropna().tail(5)

    recent_sp500 = ""
    for dt,row in recent_df.iterrows():
        recent_sp500 += f"{dt.strftime('%Y-%m-%d')}: "
        recent_sp500 += f"{row['SP500']:.2f}"
        recent_sp500 += f"({row['Daily_return']:+.2f})%\n"


    market_summary = "" 
    market_summary += "====今日行情====\n"
    market_summary += f"最新有效交易日期：{date}\n"
    market_summary += f"S&P500交易价格为{sp500:.2f}\n"
    market_summary += f"相比与上一个交易日的浮动为{Daily_return:+.2f}%\n"
    market_summary += f"近五个交易日S&P500的价格走势为：\n{recent_sp500}"

    series_ids =["DFF","DTWEXBGS","VIXCLS","DGS10","DGS2"] 
    for series_id in series_ids:
        s = market_df[series_id].dropna()
        last_val = s.iloc[-1]
        prev_val = s.iloc[-2]
        series_date = s.index[-1].strftime("%Y-%m-%d")

        market_summary += f"===={series_id}====\n"
        market_summary += f"最新有效日期：{series_date}\n"
        market_summary += f"最新有效值为：{last_val:.2f}\n"
        market_summary += f"相比于上一日的波动为：{last_val-prev_val:+.2f}\n"

    DGS_df = market_df[["DGS10","DGS2"]].dropna()
    DGS_return = DGS_df["DGS10"] - DGS_df["DGS2"]

    recent_DGS = ""
    for dt,val in DGS_return.tail(5).items():
        recent_DGS += f"{dt.strftime('%Y-%m-%d')} "
        recent_DGS += f"美债利差（DGS10-DGS2）：{val:+.2f}%\n"


    market_summary += "\n"
    market_summary += recent_DGS

    return market_summary

def build_news_summary():
    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")

    if not API_KEY:
            print("没有读取到新闻API_KEY")
            raise SystemExit(1)
    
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

def fetch_Qwen(market_summary,news_summary):
    load_dotenv()
    api_key = os.getenv("Qwen_api_key")

    if not api_key:
        print("没有读取到千问API_KEY")
        raise SystemExit(1)
    
    print("正在将提示词发送给Qwen...")
    
    client = OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    user_prompt = market_summary + "\n\n" + news_summary

    SYSTEM_PROMPT = Path("prompts/macro_analyst.md").read_text(encoding="utf-8")
    resp = None
    for i in range(3):
        try:
            resp = client.chat.completions.create(
                model="qwen-plus",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
            )
            break
            
        except Exception as e:
            resp = None
            print(f"第{i+1}次调用Qwen失败,{e}")
            time.sleep(2)

    if resp is None:
        raise SystemExit(1)

    report = resp.choices[0].message.content

    return report

def update_readme(report, today):
    readme_path = Path("README.md")
    content = readme_path.read_text(encoding="utf-8")

    new_block = (
        f"<!-- REPORT_START -->\n"
        f"<details>\n"
        f"<summary>📅 点击展开最新日报（{today}）</summary>\n\n"
        f"{report}\n\n"
        f"</details>\n"
        f"<!-- REPORT_END -->"
    )

    pattern = r"<!-- REPORT_START -->.*?<!-- REPORT_END -->"
    updated = re.sub(pattern, lambda _: new_block, content, flags=re.DOTALL)

    readme_path.write_text(updated, encoding="utf-8")
    print("已同步更新 README.md")

def make_report(market_df,return_df):
    data_prompt = build_market_summary(market_df,return_df)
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

    print(f"已保存报告：{report_path.resolve()}")

    update_readme(report, today)

if __name__ == "__main__":
    data_dir =Path("data")
    sp500_path = data_dir/"SP500.csv"
    daily_return_path = data_dir/"SP500_daily_return.csv"
    
    return_df = pd.read_csv(daily_return_path,index_col=0,parse_dates=True)
    market_df = pd.read_csv(sp500_path,index_col=0,parse_dates=True)

    make_report(market_df,return_df)