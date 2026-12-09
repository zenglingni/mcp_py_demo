import pytest
import json
from unittest.mock import patch, AsyncMock, MagicMock

# 引入你的业务模块（确保 llm_mcp_react_agent.py 在同一个目录）
import llm_mcp_react_agent

@pytest.mark.asyncio
@patch("llm_mcp_react_agent.streamable_http_client")
@patch("llm_mcp_react_agent.ClientSession")
@patch("llm_mcp_react_agent.llm_client.chat.completions.create")
async def test_agent_self_correction_on_bad_params(mock_llm_create, mock_client_session, mock_stream_client):
    """
    测试目标：当大模型传入错误参数导致工具执行失败时，Agent 是否能捕获异常，并触发大模型重试。
    """
    # ==========================================
    # 1. 基础 Mock 设置 (隔离网络与底层 ClientSession)
    # ==========================================
    mock_stream_client.return_value.__aenter__.return_value = (MagicMock(), MagicMock(), MagicMock())
    mock_session_instance = AsyncMock()
    mock_client_session.return_value.__aenter__.return_value = mock_session_instance

    # 伪造工具列表
    mock_tool = MagicMock()
    mock_tool.name = "add"
    mock_tool.description = "加法"
    mock_tool.inputSchema = {"type": "object"}
    mock_session_instance.list_tools.return_value.tools = [mock_tool]

    # ==========================================
    # 2. 核心：模拟大模型的 3 次回复 (故意犯错 -> 修正 -> 总结)
    # ==========================================
    # 第一次：大模型犯傻，传了字符串 "abc"
    mock_tool_call_bad = MagicMock()
    mock_tool_call_bad.id = "call_bad"
    mock_tool_call_bad.function.name = "add"
    mock_tool_call_bad.function.arguments = json.dumps({"a": "abc", "b": 456})
    mock_msg_1 = MagicMock()
    mock_msg_1.tool_calls = [mock_tool_call_bad]

    # 第二次：大模型看到报错后，修正参数重新调用
    mock_tool_call_good = MagicMock()
    mock_tool_call_good.id = "call_good"
    mock_tool_call_good.function.name = "add"
    mock_tool_call_good.function.arguments = json.dumps({"a": 123, "b": 456})
    mock_msg_2 = MagicMock()
    mock_msg_2.tool_calls = [mock_tool_call_good]

    # 第三次：大模型拿到正确结果，生成最终回答
    mock_msg_3 = MagicMock()
    mock_msg_3.tool_calls = None
    mock_msg_3.content = "123 + 456 = 579"

    # 配置大模型的连续返回
    mock_llm_create.side_effect = [
        MagicMock(choices=[MagicMock(message=mock_msg_1)]),
        MagicMock(choices=[MagicMock(message=mock_msg_2)]),
        MagicMock(choices=[MagicMock(message=mock_msg_3)])
    ]

    # ==========================================
    # 3. 核心：模拟 MCP 服务端的 Pydantic 校验拦截
    # ==========================================
    mock_call_result = MagicMock()
    mock_call_result.content = [MagicMock(text="579")]
    
    # 第一次抛异常，第二次成功
    mock_session_instance.call_tool.side_effect = [
        Exception("Validation Error: a is not an integer"), # 模拟报错
        mock_call_result                                    # 模拟重试成功
    ]

    # ==========================================
    # 4. 执行 Agent (触发完整的 while 循环与重试逻辑)
    # ==========================================
    await llm_mcp_react_agent.run_mcp_agent()

    # ==========================================
    # 5. 核心断言
    # ==========================================
    # 验证 LLM 被调用了 3 次
    assert mock_llm_create.call_count == 3
    # 验证 MCP 工具被调用了 2 次
    assert mock_session_instance.call_tool.call_count == 2
    
    # 解决引用问题：获取第二次调用时的 messages 列表，遍历查找错误信息
    second_call_args = mock_llm_create.call_args_list[1]
    messages_for_retry = second_call_args[1]["messages"]
    
    # 寻找 role 为 tool 并且内容包含 Validation Error 的消息
    error_content = next(
        (msg["content"] for msg in messages_for_retry if msg.get("role") == "tool"), 
        None
    )
    assert error_content is not None, "上下文中没有找到工具返回的消息"
    assert "Validation Error" in error_content, "错误信息未正确反哺给大模型"