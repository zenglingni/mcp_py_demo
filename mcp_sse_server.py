from mcp.server import MCPServer

# v2.1.1 业务层入口 MCPServer
mcp_server = MCPServer("demo-sse-mcp-server")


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
    # 内置启动streamable‑http服务，自动暴露 /mcp 端点
    mcp_server.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8002
    )
