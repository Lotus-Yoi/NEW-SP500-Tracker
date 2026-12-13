获取每日S&P500价格，并绘制近三十日的价格波动。

目前在`Github Actions`上每天自动运行并返回结果

### 后续更新
- 引入新闻API与LLM分析波动原因

### 运行结果
![SP500 Index](data/SP500.png)

### 更新日志

#### V1.2
- 为SP500表格添加新指标`"DFF","DGS10","DGS2","DTWEXBGS","VIXCLS"`
- 新增SP500价格每日变化柱状图

#### V1.1

- 通过Github Actions实现自动运行