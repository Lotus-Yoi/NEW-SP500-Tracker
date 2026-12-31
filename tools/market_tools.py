import requests
import time
from datetime import datetime,timedelta
import pandas as pd
from io import StringIO
import os
from dotenv import load_dotenv



def get_fred_series(series_id,days=30):
    days = max(days, 7)
    now = datetime.now()
    last_30days = now - timedelta(days=days)

    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    params = {
        "id":series_id,
        "cosd":last_30days.strftime("%Y-%m-%d")
    }

    resp = None
    print(f"[工具] 正在查询 FRED: {series_id} (近{days}天)")
    for i in range(3):
        try:
            resp = requests.get(url,params=params,timeout=30)
            resp.raise_for_status()
            break

        except requests.exceptions.RequestException as e:
            print(f"第{i+1}次数据获取失败，{e}")
            resp = None
            time.sleep(2)
        

    if resp is None:
        return f"查询fred指标{series_id}失败，请检查输入series_id是否有误"

    df = pd.read_csv(StringIO(resp.text),na_values=".").dropna()

    if df.empty:
        return f"近{days}天未找到有效的{series_id}数据，请增加查询的范围"

    if len(df)>=60:
        return f"共找到{len(df)}条有效数据：仅保留60条" + df.tail(60).to_csv(index=False)
    
    return df.tail(60).to_csv(index=False)

def get_stock_quote(symbol):
    print(f"[工具] 正在查询个股行情: {symbol}")
    symbol = symbol.strip().upper()

    load_dotenv()
    API_KEY =os.getenv("Finnhub_api_key")
    if API_KEY is None:
        return "未读取到Finnhub_api_key"

    url = "https://finnhub.io/api/v1/quote"
    params={"symbol":symbol}
    headers = {"X-Finnhub-Token": API_KEY}

    resp = None
    for i in range(3):
        try:
            resp = requests.get(url,params=params,headers=headers,timeout=30)
            resp.raise_for_status()
            break

        except requests.exceptions.RequestException as e:
            print(f"第{i+1}次获取数据失败，{e}")
            resp = None
            time.sleep(2)

    if resp is None:
        return f"未获取到{symbol}，请确认输入了正确的公司股票代码或者检查网络问题"

    data = resp.json()

    if data.get("dp") is None or data.get("c") == 0:
        return f"未查到 '{symbol}' 的行情，请确认传入的是美股 Ticker 代码（如 'NVDA' 而非公司全名）"

    symbol_index = ""
    symbol_index += f"今日{symbol}的最新交易价格为{data.get('c'):.2f}\n"
    symbol_index += f"今日涨跌幅为{data.get('dp'):+.2f}%"

    return symbol_index


            
