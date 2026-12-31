import requests
import time
from pathlib import Path
import pandas as pd
from io import StringIO
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

def fetch_data(series_id):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"

    start_time = time.time()- 30*24*60*60
    start_date = time.strftime(
        "%Y-%m-%d",
        time.localtime(start_time)
    )

    params = {
        "id" : series_id,
        "cosd" : start_date
    }
    response = None
    for i in range(3):
        try:
            response = requests.get(url,params=params,timeout=30)
            response.raise_for_status()
            break
        except requests.exceptions.RequestException as e :
            response = None
            print(f"第{i+1}次获取数据失败,{e}")
            time.sleep(2)

    if response is None:
        print("请求时发生错误")
        raise SystemExit(1)

    return response

def make_df(response,series_id):
    df = pd.read_csv(StringIO(response.text))

    df["observation_date"] = pd.to_datetime(
        df["observation_date"],
        errors="coerce"
        )
    df[series_id] = pd.to_numeric(
        df[series_id],
        errors="coerce"
        )

    df = df.set_index("observation_date")

    full_dates = pd.date_range(
    start=df.index.min(),
    end=df.index.max(),
    freq="1D"
    )

    df = df.reindex(full_dates)
    df.index.name = "observation_date"

    return df

def get_market_data(series_ids):
    market_data = {}

    for series_id in series_ids:
        response = fetch_data(series_id)
        market_data[series_id] = make_df(response,series_id)
        print(f"已获取{series_id}")

    market_df = pd.concat(market_data.values(),axis=1)
    market_df.index.name = "observation_date"

    return market_df

def update_csv(market_df):
    data_dir = Path("data")

    data_dir.mkdir(parents=True,exist_ok=True)

    file_path = data_dir / "SP500.csv"

    if file_path.exists():
        print("本地数据已存在,正在更新")

        old_data = pd.read_csv(
            file_path,
            index_col = 0,
            parse_dates = True
        )

        old_data.index.name = "observation_date"

        new_data = pd.concat([old_data,market_df])
        new_data = new_data[
            ~new_data.index.duplicated(keep="last")
        ]
        new_data = new_data.sort_index()

    else:
        print("正在创建本地数据")
        new_data = market_df

    new_data.to_csv(file_path)

    print(f"已成功保存文件{file_path.resolve()}")

def get_daily_return(df):

    file_path = Path("data") / "SP500_daily_return.csv"

    daily_return_df = df[["SP500"]].dropna().copy()  
    
    daily_return_df["Daily_return"] = daily_return_df["SP500"].pct_change()*100

    daily_return_df.to_csv(file_path)

    print(f"已成功保存文件{file_path.resolve()}")

    return daily_return_df

def painting(daily_return_df):
    fig,(ax1,ax2) =plt.subplots(
        2,1,
        figsize=(14,7),
        sharex=True
        )

    ax1.plot(
        daily_return_df.index,
        daily_return_df["SP500"],
        label="SP500"
        )

    for x, y in zip(daily_return_df.index, daily_return_df["SP500"]):
        ax1.annotate(
            f"{y:.2f}",
            (x, y),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            arrowprops={"arrowstyle": "->"}
        )

    ax1.set_title("SP500 Index & Daily Return")
    ax1.set_ylabel("Index Value")
    ax1.grid(True)
    ax1.legend()

    colors = [
        "green" if val >=0 else "red"
        for val in daily_return_df["Daily_return"]
    ]

    ax2.bar(
        daily_return_df.index,
        daily_return_df["Daily_return"],
        color=colors,
        width=0.6
    )
    ax2.axhline(0,color="black",linewidth=0.8)
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Daily Return (%)")
    ax2.grid(True)

    today = daily_return_df.index.max()

    ticks = pd.date_range(
        end=today,
        periods=30,
        freq="1D"
    )

    ax2.set_xticks(ticks)
    ax2.xaxis.set_major_formatter(
        mdates.DateFormatter("%m-%d")
    )

    ax2.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    fig.savefig(
    Path("data") / "SP500.png",
    dpi=300,
    bbox_inches="tight"
    )
    plt.close(fig)
def get_SP500_index():
    series_ids =["SP500","DFF","DGS10","DGS2","DTWEXBGS","VIXCLS"] 
    market_df = get_market_data(series_ids)

    lastest_date = market_df["SP500"].last_valid_index()
    print(f"最新有效数据日期：{lastest_date}")

    update_csv(market_df)

    daily_return_df = get_daily_return(market_df)
    painting(daily_return_df)

    return market_df, daily_return_df

if __name__ == "__main__":
    get_SP500_index()