import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from tools.tool_schemas import TOOLS, TOOL_MAP

TEST_SOP = """你是一位严谨的美股宏观分析助手。
【工作规则】
1. 严禁编造数据！凡是需要确认的股价或宏观数据，必须先调用工具核实后再下结论。
2. 如果工具提示数据为空或代码有误，请根据提示调整参数后重试。
3. 拿到足够证据后，用简洁的大白话输出分析结论，并在括号里标注依据。
"""


def run_agent(user_question, max_steps=5):
    load_dotenv()
    api_key = os.getenv("Qwen_api_key")
    if not api_key:
        raise RuntimeError("没有读取到 Qwen_api_key")

    client = OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # 对话记录本：记下“规则 + 你的提问 + 后续每一次调工具的过程”
    messages = [
        {"role": "system", "content": TEST_SOP},
        {"role": "user", "content": user_question},
    ]

    # 乒乓球循环（最多 5 轮，防止死循环烧 Token）
    for step in range(1, max_steps + 1):
        print(f"\n--- Agent 第 {step} 轮思考 ---")
        resp = client.chat.completions.create(
            model="qwen-plus",
            messages=messages,
            tools=TOOLS,
        )
        msg = resp.choices[0].message

        # 情况 A：千问不再按按钮，说明信息够了，直接交卷！
        if not msg.tool_calls:
            return msg.content

        # 情况 B：千问决定按按钮！先把它的“决定”记进对话本
        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments or "{}")
            print(f"[Agent 决定调用] {func_name}({args})")

            func = TOOL_MAP.get(func_name)
            if not func:
                result = f"错误：未找到名为 {func_name} 的工具"
            else:
                try:
                    # **args 的大白话：把字典 {"symbol": "AMD"} 自动拆成 symbol="AMD" 传进函数
                    result = func(**args)
                except Exception as e:
                    result = f"调用工具 {func_name} 时出错：{e}"

            # 把工具查回来的结果塞回对话本，下一轮循环发给千问继续思考
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    return "已达到最大思考步数，请根据已有信息重试。"


if __name__ == "__main__":
    # 消防演习考题：同时考它查 FRED 原油 + 查个股 AVGO + 自己处理月度指标 UNRATE！
    question = (
        "【今日模拟底牌】标普500大跌 -2.1%。"
        "大盘新闻提到：1. 中东局势紧张引发国际油价异动；"
        "2. 博通(AVGO)盘中波动剧烈；3. 市场同时关注近期美国失业率趋势。"
        "请帮我核实相关数据并给出简短总结。"
    )
    answer = run_agent(question)
    print("\n========== Agent 最终回答 ==========")
    print(answer)