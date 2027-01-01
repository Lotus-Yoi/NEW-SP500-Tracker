from fetchers.sp500 import get_SP500_index
from analysis.llm_analysis import make_report

def main():
    print("=== 第 1 步：更新 SP500 与宏观数据 ===")
    market_df,return_df = get_SP500_index()

    print("=== 第 2 步：抓取新闻并生成千问日报 ===")
    make_report(market_df,return_df)

if __name__ == "__main__":
    main()
