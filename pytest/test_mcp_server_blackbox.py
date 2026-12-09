import pytest
import httpx
import json

# 你的 MCP Server 地址
MCP_URL = "http://127.0.0.1:8002/mcp"

@pytest.mark.asyncio
async def test_mcp_server_initialize():
    """
    测试点：直接通过 HTTP 请求，验证 MCP Server 是否能正常完成初始化握手。
    这个测试完全不需要导入任何 Agent 代码！
    """
    async with httpx.AsyncClient() as client:
        # 构造 MCP 标准的初始化请求报文 (JSON-RPC 2.0)
        init_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "pytest-blackbox", "version": "1.0"}
            }
        }
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"
        }
        
        # 发送真实的 HTTP 请求
        response = await client.post(MCP_URL, json=init_payload, headers=headers)
        
        # 核心断言：HTTP 请求成功
        assert response.status_code == 200, f"服务端返回错误码: {response.status_code}"
        
        # 打印出来看看服务端到底回了什么
        print(f"\n✅ 服务端响应: {response.text[:1000]}...")
        
        # 如果服务端返回的是 JSON（有时流式传输会返回 SSE）
        if "application/json" in response.headers.get("content-type", ""):
            res_json = response.json()
            assert "result" in res_json
            assert res_json["result"]["serverInfo"]["name"] == "demo-sse-mcp-server"
