import pytest
import os
import asyncio
from dotenv import load_dotenv
from openai import OpenAI
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

llm_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

@pytest.mark.asyncio
async def test_agent_tool_call():
    """测试 Agent 是否能正确调用 MCP 工具并计算"""
    mcp_url = os.getenv("MCP_STREAMABLE_URL")
    
    async with streamable_http_client(mcp_url) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_resp = await session.list_tools()
            
            # 1. 构造工具列表
            openai_tools = [{
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description or "",
                    "parameters": getattr(t, "inputSchema", {})
                }
            } for t in tools_resp.tools]

            # 2. 提问
            messages = [{"role": "user", "content": "帮我计算 123 + 456"}]
            
            resp = llm_client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL"),
                messages=messages,
                tools=openai_tools,
                tool_choice="auto"
            )
            llm_msg = resp.choices[0].message
            
            # 3. 核心断言：模型是否决定调用工具？
            assert llm_msg.tool_calls is not None, "Agent 没有调用任何工具！"
            
            tool_call = llm_msg.tool_calls[0]
            fn_name = tool_call.function.name
            import json
            fn_args = json.loads(tool_call.function.arguments)
            
            # 4. 核心断言：调用的工具名称和参数是否完全正确？
            assert fn_name == "add", f"期望调用 add，实际调用 {fn_name}"
            assert fn_args["a"] == 123, f"参数 a 错误: {fn_args['a']}"
            assert fn_args["b"] == 456, f"参数 b 错误: {fn_args['b']}"
            
            # 5. 实际执行工具
            result = await session.call_tool(fn_name, fn_args)
            result_text = result.content[0].text
            
            # 6. 核心断言：工具返回结果是否正确？
            assert result_text == "579", f"计算结果错误: {result_text}"
            
            print("\n✅ 测试通过！")
            print(f"👉 成功拦截并断言工具调用: {fn_name}, 参数: {fn_args}")
            print(f"👉 工具返回结果: {result_text}")
