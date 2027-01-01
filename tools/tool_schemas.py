from tools.market_tools import get_fred_series, get_stock_quote
from tools.news_tools import search_news

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_fred_series",
            "description": (
                "从美联储 FRED 数据库查询指定宏观经济指标或大盘指数的历史数值。"
                "注意：FRED 仅返回原始收盘数值，不自带涨跌幅；若需核实单日涨跌，请至少查询 days=7 以便对比相邻交易日。"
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
                        "description": "查询最近多少天的数据，默认 30；日度指标至少 7，月度/季度指标建议传 180 或 365",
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
    {
        "type": "function",
        "function": {
            "name": "search_news",
            "description": (
                "通过 Google News 按英文关键词搜索最新财经新闻（返回时间、来源媒体和标题）。"
                "当发现某只股票大幅异动需要找原因，或需要查证某个宏观/突发事件（如美联储讲话、油价异动、高管变动）时调用。"
                "关键词请保持简洁（2~4 个英文词），查个股时建议带上股票代码或 'stock'（例如 'NVDA stock'、'Fed interest rate'）。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "简洁的英文搜索关键词，例如 'TSLA stock'、'Middle East oil'",
                    },
                    "days": {
                        "type": "integer",
                        "description": "搜索最近几天的新闻，默认 2；若无结果可适当放大至 7",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "最多返回条数，默认 10",
                    },
                },
                "required": ["query"],
            },
        },
    },
]

TOOL_MAP = {
    "get_fred_series": get_fred_series,
    "get_stock_quote": get_stock_quote,
    "search_news": search_news,
}