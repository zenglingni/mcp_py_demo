import uvicorn
from mcp.server.fastmcp import FastMCP

# 官方原生业务层入口 FastMCP
mcp_server = FastMCP("demo-sse-mcp-server")


@mcp_server.tool()
async def hello_sse(name: str) -> str:
    """向指定的人发送问候
    Args:
        name: 需要问候的人名
    """
    return f"✅ Hello {name}, MCP Streamable‑HTTP 调用成功!"


@mcp_server.tool()
async def add(a: int, b: int) -> int:
    """两个数字相加
    Args:
        a: 数字1
        b: 数字2
    """
    return a + b


if __name__ == "__main__":
    # 获取官方提供的 streamable-http ASGI 实例，并用 uvicorn 启动
    app = mcp_server.streamable_http_app()
    uvicorn.run(app, host="127.0.0.1", port=8002)
