import os
import json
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

async def run_mcp_agent():
    mcp_url = os.getenv("MCP_STREAMABLE_URL")
    # ✅ 修改后
    async with streamable_http_client(mcp_url) as (read_stream, write_stream, _):
    #async with streamable_http_client(mcp_url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_resp = await session.list_tools()

            openai_tools = []
            for tool in tools_resp.tools:
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        # ✅ 修改后
                        "parameters": tool.inputSchema
                    }
                })

            # 这里的 query 可以通过环境变量读取，以便 mcptest 动态注入
            user_query = os.getenv("MCP_TEST_QUERY", "帮我计算 123 + 456")
            messages = [{"role": "user", "content": user_query}]

            while True:
                resp = llm_client.chat.completions.create(
                    model=os.getenv("DEEPSEEK_MODEL"),
                    messages=messages,
                    tools=openai_tools,
                    tool_choice="auto"
                )

                llm_msg = resp.choices[0].message
                
                if not llm_msg.tool_calls:
                    print("\n✨ Agent最终回答：")
                    print(llm_msg.content)
                    break

                messages.append(llm_msg.model_dump())

                for tool_call in llm_msg.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)
                    
                    try:
                        tool_result = await session.call_tool(fn_name, fn_args)
                        result_text = tool_result.content[0].text
                        print(f"📦 调用工具: {fn_name}, 参数: {fn_args}")
                        
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result_text
                        })
                    except Exception as e:
                        error_msg = f"工具执行失败！错误原因: {str(e)}。请检查参数格式并重试。"
                        print(f"❌ {error_msg}")
                        
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": error_msg
                        })

if __name__ == "__main__":
    asyncio.run(run_mcp_agent())
