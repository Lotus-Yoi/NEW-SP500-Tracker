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

    messages = [
        {"role": "system", "content": TEST_SOP},
        {"role": "user", "content": user_question},
    ]

    for step in range(1, max_steps + 1):
        print(f"\n--- Agent 第 {step} 轮思考 ---")
        resp = client.chat.completions.create(
            model="qwen-plus",
            messages=messages,
            tools=TOOLS,
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            print("[Agent 收集完毕，正在生成最终报告]")
            return msg.content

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
                    result = func(**args)
                except Exception as e:
                    result = f"调用工具 {func_name} 时出错：{e}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    return "已达到最大思考步数，请根据已有信息重试。"


if __name__ == "__main__":
    question = (
    "帮我看看最近英伟达(NVDA)和特斯拉(TSLA)的最新股价表现，"
    "如果其中某只波动较大，自己去搜一下它最近的新闻找找原因，"
    "再顺便帮我查一下最近 14 天标普500(SP500)的走势，给我一份简短总结。"
    )   
    answer = run_agent(question)
    print("\n========== Agent 最终回答 ==========")
    print(answer)