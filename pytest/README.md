这份 `README.md` 将你这几天的实战成果、避坑经验、架构设计与测试思想进行了完美的体系化梳理。它不仅是一份开源项目说明，更是一份**极具含金量的“技术简历”**。

你可以直接新建 `README.md` 文件，将以下内容全部复制进去，然后 Push 到 GitHub。

---

# MCP ReAct Agent 与全链路质量保障体系

本项目是一个基于 **Model Context Protocol (MCP)** 协议与 LLM 的 AI Agent 工业级实战项目。项目包含基于 `Streamable HTTP` 的 MCP Server、具备并行工具调用与自我纠错能力的 Agent 客户端，并构建了覆盖**黑盒协议测试、白盒单测（Mock）、意图路由数据驱动测试与性能压测**的完整 CI/CD 质量保障矩阵。

## 🌟 核心特性

*   **MCP Server 服务端**：基于官方 `FastMCP` 实现，使用 `uvicorn` 提供高并发支持，暴露 SSE (Server-Sent Events) 流式传输端点。
*   **ReAct Agent 客户端**：支持大模型**并行工具调用 (Parallel Tool Calling)**。引入异常捕获机制，当工具参数校验失败时，将 Error 反哺大模型触发**自我纠错重试**。
*   **全矩阵自动化测试**：
    *   **黑盒协议测试**：用 `httpx` 直接发送 JSON-RPC 报文，验证 Server 握手与 SSE 响应（0.08s 极速闭环）。
    *   **白盒单测**：用 `unittest.mock` 精准断言“参数错误 -> 重试 -> 总结”的容错逻辑（0.05s，零网络依赖）。
    *   **意图路由测试**：用 `@pytest.mark.parametrize` + 底层 API Mock，零成本验证模型是否“乱调工具”（0.29s 跑完 4 个用例）。
*   **性能评估**：基于 `EvalScope` 产出并发压测报告，量化评估 TTFT、TPOT 与吞吐量水位。

---

## 📂 项目结构

```text
mcp_py_demo/
├── .env                                  # 环境变量配置（请自行配置）
├── mcp_sse_server.py                     # MCP 服务端（FastMCP）
├── llm_mcp_react_agent.py                # Agent 客户端（含自我纠错）
└── pytest/                               # 自动化测试目录
    ├── pytest.ini                        # pytest 配置文件
    ├── test_mcp_server_blackbox.py       # 黑盒协议测试
    ├── test_agent_self_correction.py     # 白盒单测（异常反哺重试）
    ├── test_agent_mock_parametrize.py    # 意图路由数据驱动测试
    └── eval_perf.py                      # EvalScope 压测脚本
```

---

## 🛠️ 环境准备

**⚠️ 核心依赖提醒**：为了保证底层 MCP 通信协议与当前生态工具的兼容性，`mcp` SDK 必须锁定在 `2.0` 以下。

```bash
# 1. 安装基础依赖，强制 mcp < 2
pip install openai python-dotenv pytest pytest-asyncio httpx
pip install "mcp<2"

# 2. 安装 EvalScope 性能压测工具
pip install evalscope
pip install "evalscope[mcp]"
```

### 配置 `.env` 文件
在根目录下创建 `.env`：
```env
DEEPSEEK_API_KEY=sk-你的真实API_KEY
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
MCP_STREAMABLE_URL=http://127.0.0.1:8002/mcp
```

---

## 🚀 快速开始与测试验证

### 1. 启动 MCP Server
```bash
python mcp_sse_server.py
```
*(看到 `Uvicorn running on http://127.0.0.1:8002` 即代表成功)*

### 2. 手动运行 Agent（验证并行与重试）
```bash
python llm_mcp_react_agent.py
```

### 3. 执行全矩阵自动化测试 (Pytest)
进入 `pytest` 目录执行：
```bash
cd pytest
pytest -s -v
```
*你会发现所有测试都在毫秒级跑完，且无需真实消耗大模型 Token。*

---

## 🧗‍♂️ 核心工程实践与踩坑记录 (Troubleshooting)

在构建本项目的过程中，解决了多个 AI Agent 测试领域的深水区问题：

1.  **MCP SDK 版本兼容陷阱**：
    *   旧版 `streamable_http_client` 返回 3 个值，新版返回 2 个。
    *   旧版工具属性为 `tool.inputSchema`（驼峰），新版为 `input_schema`（蛇形）。
    *   **解法**：锁定 `mcp<2`，使用 `getattr(tool, "inputSchema", {})` 做兼容。
2.  **拒绝花架子测试工具 (`mcptest`)**：
    *   发现该工具底层基于拦截 `stdin/stdout`，无法捕获走 HTTP 网络的请求，且存在隔离环境导致 `0.01s` 闪退的 Bug。
    *   **解法**：果断弃用，回归代码级 `pytest` 才是高可用保障的王道。
3.  **Mock 可变对象的引用坑**：
    *   在使用 `unittest.mock` 断言上下文时，发现 `call_args_list` 记录的是可变列表的引用，导致被后续循环篡改。
    *   **解法**：断言时遍历上下文查找，替代简单的 `[-1]` 索引。
4.  **Mock 拦截路径失效**：
    *   `@patch` 路径稍有拼写错误，就会导致 Mock 失效，真实请求打到线上导致报 402 错误。
    *   **解法**：直接拦截最底层的 SDK 类：`@patch("openai.resources.chat.completions.Completions.create")`，确保 100% 拦截率。

---

## 📈 EvalScope 性能压测数据沉淀

在 `Parallel 1, 2, 4` 的并发压测下，系统表现出极佳的稳定性：
*   **完美线性扩展**：并发从 1 到 4，吞吐量 (RPS) 从 `1.29` 飙升至 `4.62`，成功率保持 **100%**。
*   **极速响应**：首字延迟 (TTFT) 稳定在 **500ms - 560ms** 之间。
*   **算力排队现象**：并发达到 4 时，TPOT (每 Token 耗时) 从 `7.6ms` 微增至 `10.8ms`，符合高并发下的底层 GPU 资源分流规律。

---

## 💡 关于 AI 测试架构的思考

大模型的输出具有不确定性，传统的黑盒断言无法满足 AI 业务的 CI/CD 需求。本项目的分层测试策略如下：
1.  **协议层**：用 `httpx` 发原生 JSON-RPC 报文，验证通信连通性。
2.  **业务逻辑层**：利用 `Mock` 直接拦截底层网络请求，通过 `side_effect` 模拟模型传错参数，断言 Agent 能否捕获异常并重试；通过 `parametrize` 维护意图矩阵，断言模型是否发生“幻觉调用”。
3.  **性能层**：利用 `EvalScope` 摸清大模型 API 在不同并发下的性能水位。

**只有用开发思维武装测试，才能在 AI 时代保障系统的高可用。**