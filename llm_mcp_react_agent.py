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

            # 故意问一个会触发边界情况的问题，或者我们可以在执行时人为注入错误
            user_query = "帮我计算 123 + 456等于多少"
            messages = [{"role": "user", "content": user_query}]

            # 我们用 while 循环来支持“发现错误 -> 重新请求”的闭环
            while True:
                resp = llm_client.chat.completions.create(
                    model=os.getenv("DEEPSEEK_MODEL"),
                    messages=messages,
                    tools=openai_tools,
                    tool_choice="auto"
                )

                llm_msg = resp.choices[0].message
                
                # 如果没有工具调用，说明大模型已经给出了最终回答，退出循环
                if not llm_msg.tool_calls:
                    print("\n✨ Agent最终回答：")
                    print(llm_msg.content)
                    break

                print(f"\n🤖 LLM思考：需要调用 {len(llm_msg.tool_calls)} 个工具")
                messages.append(llm_msg.model_dump())

                for tool_call in llm_msg.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)
                    
                    print(f"\n🔨 执行MCP工具: {fn_name}, 参数: {fn_args}")

                    try:
                        # --- 模拟报错（仅用于演示，实际项目中删掉这行） ---
                        # 假设大模型犯傻，把 a 传成了字符串 "abc"
                        if fn_name == "add": 
                            fn_args = {"a": "abc", "b": 456} # 强制引发类型错误
                        
                        # 真正执行 MCP 工具
                        tool_result = await session.call_tool(fn_name, fn_args)
                        
                        # 成功提取文本
                        result_text = tool_result.content[0].text
                        print(f"📦 MCP工具返回: {result_text}")
                        
                        # 把成功的结果塞回去
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result_text
                        })

                    except Exception as e:
                        # ❗ 核心：捕获异常，把错误信息作为结果喂给大模型
                        error_msg = f"工具执行失败！错误原因: {str(e)}。请检查参数格式并重试。"
                        print(f"❌ {error_msg}")
                        
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": error_msg
                        })
                        # 注意：这里我们不要 break，而是让它把 error_msg 发给大模型，
                        # 大模型看到报错后，会在下一轮循环里重新思考并修正参数。

if __name__ == "__main__":
    asyncio.run(run_mcp_agent())
