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

    async with streamable_http_client(mcp_url) as (read_stream, write_stream):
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
                        "parameters": tool.input_schema
                    }
                })

            user_query = "帮我跟王五打个招呼，再计算 123 + 456等于多少"
            messages = [{"role": "user", "content": user_query}]

            resp = llm_client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL"),
                messages=messages,
                tools=openai_tools,
                tool_choice="auto"
            )

            llm_msg = resp.choices[0].message
            print(f"\n🤖 LLM思考：{llm_msg}")

            if llm_msg.tool_calls:
                # assistant消息只加一次
                messages.append(llm_msg.model_dump())

                # 循环每个tool call，每条都生成独立tool消息
                for tool_call in llm_msg.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)
                    print(f"\n🔨 执行MCP工具: {fn_name}, 参数: {fn_args}")

                    tool_result = await session.call_tool(fn_name, fn_args)
                    print(f"📦 MCP工具返回内容: {tool_result.content}")

                    # 重点：每个tool_call_id对应一条tool消息
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(tool_result.content)
                    })

                # 全部tool结果返回后，再请求大模型
                final_resp = llm_client.chat.completions.create(
                    model=os.getenv("DEEPSEEK_MODEL"),
                    messages=messages
                )
                print("\n✨ Agent最终回答：")
                print(final_resp.choices[0].message.content)


if __name__ == "__main__":
    asyncio.run(run_mcp_agent())
