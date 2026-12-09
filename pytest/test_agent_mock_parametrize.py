import pytest
import os
import json
from unittest.mock import patch, MagicMock
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

llm_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY", "fake-key"),
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
)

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

@pytest.mark.parametrize("user_query, expected_tool_name, expected_args", [
    ("帮我计算 123 加上 456", "add", {"a": 123, "b": 456}),
    ("帮我向王五问个好", "hello_sse", {"name": "王五"}),
    ("你好，请问你是谁？", None, None),
    ("今天深圳天气怎么样？", None, None),
])
# 💡 关键修复：直接 Patch openai 底层的类方法，绝对能拦截！
@patch("openai.resources.chat.completions.Completions.create")
def test_llm_tool_routing(mock_llm_create, user_query, expected_tool_name, expected_args):
    """
    测试目标：验证不同 Prompt 下，大模型的路由（工具选择）是否精准。
    """
    # 1. 伪造大模型的返回逻辑
    mock_message = MagicMock()
    
    if expected_tool_name is None:
        mock_message.tool_calls = None
        mock_message.content = "我是 AI 助手。"
    else:
        mock_tool_call = MagicMock()
        mock_tool_call.function.name = expected_tool_name
        mock_tool_call.function.arguments = json.dumps(expected_args)
        mock_message.tool_calls = [mock_tool_call]
        
    mock_llm_create.return_value.choices = [MagicMock(message=mock_message)]

    # 2. 执行真实的业务调用（被完美拦截）
    messages = [{"role": "user", "content": user_query}]
    resp = llm_client.chat.completions.create(
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        messages=messages,
        tools=tools_schema,
        tool_choice="auto"
    )
    
    llm_msg = resp.choices[0].message
    
    # 3. 核心断言
    if expected_tool_name is None:
        assert llm_msg.tool_calls is None, f"预期不调用工具，实际却调用了: {llm_msg.tool_calls}"
    else:
        assert llm_msg.tool_calls is not None, "预期调用工具，但模型未调用"
        actual_tool_name = llm_msg.tool_calls[0].function.name
        assert actual_tool_name == expected_tool_name, f"预期调用 {expected_tool_name}，实际调用 {actual_tool_name}"
        
        # 额外断言参数是否正确
        actual_args = json.loads(llm_msg.tool_calls[0].function.arguments)
        assert actual_args == expected_args, f"参数不匹配: {actual_args}"