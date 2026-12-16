import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
api_key = os.getenv("Qwen_api_key")

client = OpenAI(
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

response = client.chat.completions.create(
    model="qwen-plus",
    messages=[
        {"role": "system", "content": "你是一位严谨、客观的美股宏观分析师。"},
        {"role": "user", "content": "你好！请用一句话解释什么是标普500指数。"},
    ],
)

print(response.choices[0].message.content)