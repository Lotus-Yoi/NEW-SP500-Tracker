## 1.1

- 写新工具`news_tools`,初步设想使用`Google News RSS`按关键词搜索新闻，由于只能吐出干巴巴的标题，后续加入网页正文提取工具

- 注意到`finnhub`中查询同行、财报、估值的功能，财报可以写入工作流，同行和估值考虑要不要作为工具

- RSS返回的是xml，学了一下这种老古董的处理方法

- 完成了"纯血"最小单Agent的测试

## 12.30

- 梳理文件结构

- 添加工具`marker_tools.py`和工具说明`tool_schemas.py`,用于Agent自主查询市场宏观指标与个股数据

- 添加Agent最小思考循环`agent_test.py`，测试Agent工具调用能力

- 在`market_tools.py`中获取宏观指标中最小天数设置为七天，Agent调用工具的时候调用一天无法确认涨幅，有时会不进行第二次调用

## 12.27

- 将`company_news.py`的`filter_company_news`函数的提取关键词功能优化为正则边界防止筛选到错误单词

- 新增`news_utils`,将筛选新闻的逻辑提取为单独的、可选参数的函数，消灭了很多重复代码

## 12.22(gemini指导版)

- 修复 `company_news.py` 与 `LLM_analysis.py` 中重试循环的 `if resp is None` 缩进错误，加入 `time.sleep(2)` 等待与 API Key 非空校验，让三次试错真正生效
- 优化 `SP500.py` 绘图函数：将 `plt.show()` 替换为 `plt.close(fig)` 解决本地运行弹窗阻塞问题，修正图表横坐标 `Date` 与 `update_csv`、`latest_date` 拼写
- 修复 `general_news.py` 请求报错打印时 `{e}` 写在引号外的语法小问题，调整 `make_report` 在写入文件后再打印最终保存路径
- 升级 `build_market_summary`：改用列名读取数据；新增标普 500 近 5 个交易日价格与涨跌幅走势；将美债利差（`DGS10 - DGS2`）双列对齐同一日期并补充近 5 日利差走势，减少大模型幻觉；统一 f-string 内外单双引号以兼容云端 Python 3.11
- 优化 `github-actions.yml`：将 `cron` 调整为 `'30 1 * * 2-6'`（仅在美股交易日盘后运行，避免周末休市空跑），自动提交信息加入当天日期 `$(date +%F)`

## 12.21

- LLM读取市场数据改为读取内存

- 修改`DGS`拼写错误

- 将千问的系统提示词单独提出作为`SOP`

## 12.19

- 优化获取大盘新闻中申请接口函数，加入三次试错，请求时将Key放入请求头，防止报错信息暴露Key

- 筛选新闻的函数在筛选关键词时，将原本的for循环改成any


