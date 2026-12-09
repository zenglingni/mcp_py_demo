import pytest
import json
from unittest.mock import patch, AsyncMock, MagicMock

# 引入你的 Agent 模块
import llm_mcp_react_agent

@pytest.mark.asyncio
@patch("llm_mcp_react_agent.streamable_http_client")
@patch("llm_mcp_react_agent.ClientSession")
@patch("llm_mcp_react_agent.llm_client.chat.completions.create")
async def test_agent_logic_with_mock(mock_llm_create, mock_client_session, mock_stream_client):
    
    # ==========================================
    # 1. 修复 Mock 掉 MCP 底层的 HTTP 连接
    # ==========================================
    # 告诉 streamable_http_client 的 __aenter__ 返回一个包含 3 个假元素的元组
    mock_stream_client.return_value.__aenter__.return_value = (MagicMock(), MagicMock(), MagicMock())

    # 伪造 session 实例并挂载到 ClientSession
    mock_session_instance = AsyncMock()
    mock_client_session.return_value.__aenter__.return_value = mock_session_instance

    # 伪造 tools/list 的返回
    mock_tool = MagicMock()
    mock_tool.name = "add"
    mock_tool.description = "加法"
    mock_tool.inputSchema = {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}}
    mock_session_instance.list_tools.return_value.tools = [mock_tool]

    # 伪造 tools/call 的返回 (注意：因为你的代码里是 await session.call_tool，所以这里必须是 AsyncMock 才能被 await)
    mock_call_result = MagicMock()
    mock_call_result.content = [MagicMock(text="579")]
    mock_session_instance.call_tool = AsyncMock(return_value=mock_call_result)

    # ==========================================
    # 2. Mock 掉大模型的返回
    # ==========================================
    mock_tool_call = MagicMock()
    mock_tool_call.id = "call_123"
    mock_tool_call.function.name = "add"
    mock_tool_call.function.arguments = json.dumps({"a": 123, "b": 456})

    mock_msg_1 = MagicMock()
    mock_msg_1.tool_calls = [mock_tool_call]

    mock_msg_2 = MagicMock()
    mock_msg_2.tool_calls = None
    mock_msg_2.content = "123 + 456 等于 579"

    # 设置 mock 的大模型按顺序返回这两次结果
    mock_llm_create.side_effect = [
        MagicMock(choices=[MagicMock(message=mock_msg_1)]),
        MagicMock(choices=[MagicMock(message=mock_msg_2)])
    ]

    # ==========================================
    # 3. 执行被测试的 Agent 函数
    # ==========================================
    await llm_mcp_react_agent.run_mcp_agent()

    # ==========================================
    # 4. 核心断言
    # ==========================================
    # 验证大模型被调用了 2 次 (一次请求工具，一次总结)
    assert mock_llm_create.call_count == 2

    # 验证 MCP 的 call_tool 被精准调用，且参数无误
    mock_session_instance.call_tool.assert_called_once_with("add", {"a": 123, "b": 456})