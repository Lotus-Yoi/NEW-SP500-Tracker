from tools.market_tools import get_fred_series, get_stock_quote

# 1. 给千问看的“按钮说明书”（JSON 格式）
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_fred_series",
            "description": (
                "从美联储 FRED 数据库查询指定宏观经济指标或大盘指数的历史数值。"
                "常用指标代码：SP500(标普500)、NASDAQCOM(纳指)、VIXCLS(恐慌指数)、"
                "DGS10(10年期美债收益率)、DGS2(2年期美债收益率)、DFF(联邦基金利率)、"
                "DTWEXBGS(美元指数)、DCOILWTICO(WTI原油价格)、"
                "CPIAUCSL(美国CPI通胀，月度)、UNRATE(美国失业率，月度)。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "series_id": {
                        "type": "string",
                        "description": "FRED 指标代码，例如 'DCOILWTICO'、'UNRATE'",
                    },
                    "days": {
                        "type": "integer",
                        "description": "查询最近多少天的数据，默认 30；月度/季度指标建议传 180 或 365",
                    },
                },
                "required": ["series_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_quote",
            "description": (
                "查询任意美股的今日最新成交价与涨跌幅。"
                "注意：科技七巨头涨跌幅如已在初始数据中提供则无需重复查询，"
                "本工具主要用于查询新闻中提及的其他个股（如 AMD、AVGO、JPM、XOM、BA 等）。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "美股股票代码（Ticker），例如 'AMD'、'AVGO'，不要传公司全名",
                    }
                },
                "required": ["symbol"],
            },
        },
    },
]

# 2. 接线表：把千问喊的“字符串名字”映射到真正的 Python 函数
TOOL_MAP = {
    "get_fred_series": get_fred_series,
    "get_stock_quote": get_stock_quote,
}