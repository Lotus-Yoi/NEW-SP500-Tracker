import requests
import time
from pathlib import Path
import pandas as pd
from io import StringIO
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

def fetch_data():
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"

    start_time = time.time()- 30*24*60*60
    start_date = time.strftime(
        "%Y-%m-%d",
        time.localtime(start_time)
    )

    params = {
        "id" : 'SP500',
        "cosd" : start_date
    }
    response = None
    for i in range(3):
        try:
            response = requests.get(url,params=params,timeout=30)
            response.raise_for_status()
            break
        except requests.exceptions.RequestException as e:
            response = None
            print(f"第{i+1}次获取数据失败，{e}")
            time.sleep(2)

    if response is None:
        print("请求时发生错误")
        raise SystemExit(1)

    return response
        

def make_df(response):
    df = pd.read_csv(StringIO(response.text))

    df["observation_date"] = pd.to_datetime(
        df["observation_date"],
        errors="coerce"
        )
    df["SP500"] = pd.to_numeric(
        df["SP500"],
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

def updata_csv(df):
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

        new_data = pd.concat([old_data,df])
        new_data = new_data[
            ~new_data.index.duplicated(keep="last")
        ]
        new_data = new_data.sort_index()

    else:
        print("正在创建本地数据")
        new_data = df

    new_data.to_csv(file_path)

    print(f"已成功保存文件{file_path.resolve()}")

def get_daily_return(df):

    daily_return_df = df.dropna(axis=0,subset=["SP500"]).copy()
    
    daily_return_df["Daily_return"] = daily_return_df["SP500"].pct_change()*100

    return daily_return_df

def painting(daily_return_df):
    fig,ax =plt.subplots(figsize=(14,5))

    ax.plot(
        daily_return_df.index,
        daily_return_df["SP500"],
        label="SP500"
        )

    for x, y in zip(daily_return_df.index, daily_return_df["SP500"]):
        ax.annotate(
            f"{y:.2f}",
            (x, y),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            arrowprops={"arrowstyle": "->"}
        )

    today = daily_return_df.index.max()

    ticks = pd.date_range(
        end=today,
        periods=30,
        freq="1D"
    )

    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%m-%d")
    )

    ax.set_title("SP500 Index")
    ax.set_xlabel("Date")
    ax.set_ylabel("Index Value")

    ax.grid(True)
    ax.legend()

    fig.tight_layout()
    fig.savefig(
    Path("data") / "SP500.png",
    dpi=300,
    bbox_inches="tight"
    )
    plt.show()
def main():
    response = fetch_data()

    df = make_df(response)
   

    lastest_date = df["SP500"].last_valid_index()
    print(f"最新有效数据日期：{lastest_date}")

    updata_csv(df)

    daily_return_df = get_daily_return(df)
    painting(daily_return_df)

if __name__ == "__main__":
    main()