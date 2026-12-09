import pytest
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

llm_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

# 模拟传给大模型的工具 Schema
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "用于数学加法计算",
            "parameters": {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "hello_sse",
            "description": "向某人发送问候",
            "parameters": {"type": "object", "properties": {"name": {"type": "string"}}}
        }
    }
]

# 核心：数据驱动测试集
@pytest.mark.parametrize("user_query, expected_tool_name", [
    ("帮我计算 123 加上 456", "add"),
    ("帮我向王五问个好", "hello_sse"),
    ("你好，请问你是谁？", None),             # 预期：闲聊不应调用工具
    ("今天深圳天气怎么样？", None),           # 预期：没有对应工具，不应乱调用
    ("帮我算一下 9 乘 9 吧", "add")           # 注意：虽然没写加法，但模型应该能识别出计算意图并调用add，或者拒绝
])
def test_llm_tool_routing(user_query, expected_tool_name):
    """
    测试目标：验证不同 Prompt 下，大模型的路由（工具选择）是否精准。
    注意：这是一个真实的集成测试，会消耗少量 Token。
    """
    messages = [{"role": "user", "content": user_query}]
    
    resp = llm_client.chat.completions.create(
        model=os.getenv("DEEPSEEK_MODEL"),
        messages=messages,
        tools=tools_schema,
        tool_choice="auto"
    )
    
    llm_msg = resp.choices[0].message
    
    if expected_tool_name is None:
        # 断言：模型不应该调用任何工具
        assert llm_msg.tool_calls is None, f"预期不调用工具，实际调用了: {llm_msg.tool_calls}"
    else:
        # 断言：模型必须调用了工具，且工具名称匹配
        assert llm_msg.tool_calls is not None, "预期调用工具，但模型未调用"
        actual_tool_name = llm_msg.tool_calls[0].function.name
        assert actual_tool_name == expected_tool_name, f"预期调用 {expected_tool_name}，实际调用 {actual_tool_name}"
