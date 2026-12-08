非常棒！你现在完成了一个非常标准且具备高级特性的 AI Agent 闭环项目：**包含了 MCP Server、LLM Client，以及 Agent 的自我纠错机制**。

下面为你准备了项目的 `README.md` 模板以及上传到 GitHub 的完整步骤。

---

### 第一步：创建 `.gitignore` 文件（非常重要）

因为你的项目里有 `.env` 文件（包含你的 DeepSeek API Key），千万不能传到 GitHub 上。

在 `mcp_py_demo` 目录下新建 `.gitignore` 文件，填入以下内容：

```text
# 敏感信息
.env
.env.local

# Python 编译缓存
__pycache__/
*.py[cod]
*$py.class

# 虚拟环境
venv/
env/
.conda/

# macOS 系统文件
.DS_Store
```

---

### 第二步：创建 `README.md`

新建 `README.md` 文件，将以下内容复制进去：

```markdown
# MCP ReAct Agent Demo 🤖

本项目是一个基于 **Model Context Protocol (MCP)** 和 **大语言模型 (LLM)** 的智能体（Agent）演示项目。

项目包含一个基于 Streamable HTTP 的 MCP 服务端，以及一个具备**自我纠错（Self-Correction）**和**多工具并行调用**能力的 LLM 客户端。

## 🌟 核心特性

- **Streamable HTTP MCP Server**：基于现代 HTTP 传输协议暴露工具端点。
- **并行工具调用 (Parallel Tool Calling)**：大模型可同时发起多个工具调用请求。
- **自我纠错机制 (Self-Correction)**：当工具因参数错误执行失败时，Agent 能捕获异常，将错误信息反馈给大模型，引导其修正参数并重新调用。
- **自动兜底逻辑**：当工具彻底不可用时，大模型会自动改用自然语言计算或回答问题。

## 📂 项目结构

```text
mcp_py_demo/
├── mcp_sse_server.py         # MCP 服务端，提供 hello_sse 和 add 工具
├── llm_mcp_react_agent.py    # Agent 客户端，连接 MCP 并调用大模型
├── .env                      # 环境变量（需自行创建）
├── .env.example              # 环境变量模板
└── README.md
```

## 🛠️ 准备工作

### 1. 安装依赖

确保你的 Python 环境 >= 3.10，然后安装所需依赖：

```bash
pip install mcp openai python-dotenv
```

### 2. 配置环境变量

在根目录下创建 `.env` 文件，填入你的大模型 API 信息：

```env
# 以 DeepSeek 为例
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# MCP 服务端地址
MCP_STREAMABLE_URL=http://127.0.0.1:8002/mcp
```

## 🚀 运行方式

### 步骤 1：启动 MCP 服务端
运行服务端脚本，它将在 `8002` 端口监听：

```bash
python mcp_sse_server.py
```

### 步骤 2：启动 Agent 客户端
打开一个新的终端窗口，运行 Agent：

```bash
python llm_mcp_react_agent.py
```

## 🧠 运行机制简析

1. 客户端连接 MCP Server，获取可用工具列表（`hello_sse`, `add`）。
2. 用户发送提问（如："帮我跟王五打个招呼，再计算 123 + 456"）。
3. LLM 决策后，一次性发起 2 个并行的 Tool Call。
4. 客户端执行 Tool Call：
   - 若成功，提取文本返回给 LLM。
   - 若失败（如抛出异常），捕获错误并作为 `role: "tool"` 的消息回传给 LLM。
5. LLM 看到报错，在下一轮循环中自动修正参数并重试。
6. 最终整合所有结果，输出自然语言回答。
```

---

### 第三步：上传到 GitHub

在终端里，进入 `mcp_py_demo` 目录，依次执行以下命令：

```bash
# 1. 初始化 git 仓库
git init
git branch -M main

# 2. 添加文件并提交
git add .
# 检查一下，确保 .env 文件没被加进去！
git commit -m "feat: init MCP ReAct Agent project with self-correction"

# 3. 去 GitHub 网页端，新建一个仓库（例如命名 mcp_py_demo），不要勾选 README 和 .gitignore。

# 4. 关联远程仓库（替换成你自己的 GitHub 仓库地址）
git remote add origin https://github.com/你的用户名/mcp_py_demo.git

# 5. 推送代码
git push -u origin main
```

---

### 💡 提交前最终检查
在敲下 `git add .` 之后，敲一下 `git status`，**务必确认以下两件事**：
1. `__pycache__/` 文件夹没被 add 进去。
2. `.env` 文件没被 add 进去。

如果发现 `.env` 被加进去了，立刻执行 `git rm --cached .env`，然后再提交。

完成这三步，你就拥有了一个非常拿得出手的开源 Demo 啦！以后再基于这个模板去接入更多 MCP 工具（比如你的 flomo 工具），也极其方便。



这份 `README.md` 不仅记录了你如何运行这个 Agent，更把你**用 EvalScope 做标准化评测**的核心过程和踩坑经验沉淀了下来。你可以直接把它作为项目的说明文档，或者发布到 GitHub 上。

---

### 创建 `README.md`

在 `mcp_py_demo` 目录下新建 `README.md`，填入以下内容：

```markdown
# MCP ReAct Agent & EvalScope 评测实战 🚀

本项目是一个基于 **Model Context Protocol (MCP)** 构建的 AI Agent 演示项目，并接入了 **EvalScope** 进行标准化的自动化评测。

项目包含了一个基于 Streamable HTTP 的 MCP Server（提供数学计算与打招呼工具），一个具备**自我纠错（Self-Correction）**能力的 Agent 客户端，以及基于 EvalScope 的评测脚本。

## 📂 项目结构

```text
mcp_py_demo/
├── mcp_sse_server.py         # MCP 服务端，提供 add 和 hello_sse 工具
├── llm_mcp_react_agent.py    # 具备 ReAct 循环与异常捕获的 Agent 客户端
├── eval_mcp_agent.py         # 基于 EvalScope 的标准化评测脚本
├── .env                      # 环境变量（需自行创建）
├── .env.example              # 环境变量模板
└── README.md
```

## 🛠️ 环境准备与依赖安装

**⚠️ 注意：由于版本兼容性问题，`mcp` SDK 必须锁定在 2.0 以下。**

```bash
# 1. 安装基础 MCP SDK 和大模型依赖
pip install openai python-dotenv
pip install "mcp<2" 

# 2. 安装 EvalScope 及其 MCP 扩展
pip install evalscope
pip install "evalscope[mcp]"
```

### 配置环境变量

在根目录下创建 `.env` 文件：

```env
# 大模型配置（以 DeepSeek 为例）
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# MCP 服务端地址
MCP_STREAMABLE_URL=http://127.0.0.1:8002/mcp
```

---

## 🚀 运行与评测步骤

### 步骤 1：启动 MCP 服务端
打开一个终端窗口，保持服务端一直运行：
```bash
python mcp_sse_server.py
```

### 步骤 2：手动测试 Agent（可选）
打开另一个终端，运行 Agent 客户端测试：
```bash
python llm_mcp_react_agent.py
```
*(观察控制台输出，你可以看到大模型并行调用工具、遇到参数错误时自我纠错的过程)*

### 步骤 3：使用 EvalScope 进行自动化评测
同样在第二个终端中运行评测脚本：
```bash
python eval_mcp_agent.py
```

### 步骤 4：查看可视化评测报告
评测完成后，启动 EvalScope 的 Web 面板：
```bash
evalscope service --outputs ./outputs
```
浏览器打开 `http://127.0.0.1:9000` 即可查看 KPI 指标和详细的 Agent Trace 轨迹。

---

## 🧗‍♂️ EvalScope 接入踩坑记录 (Troubleshooting)

在实现 EvalScope 评测 MCP Agent 的过程中，遇到并解决了以下核心问题：

### 1. Docker 沙箱依赖缺失
*   **报错**：`ImportError: ms_enclave not found.`
*   **原因**：默认配置下，EvalScope 尝试拉起 Docker 环境执行代码。
*   **解决**：因为本地的 MCP Server 已经独立运行，无需沙箱。在 `NativeAgentConfig` 中将 `environment` 设置为 `'local'` 即可。

### 2. 协议版本冲突导致解包错误（核心坑）
*   **报错**：`ValueError: not enough values to unpack (expected 3, got 2)`
*   **原因**：最新的官方 `mcp` Python SDK（2.x 版本）中，`streamable_http_client` 返回值从 3 个变成了 2 个，而 EvalScope 1.15.1 的内部源码尚未兼容。
*   **解决**：强制降级 MCP SDK 版本，执行 `pip install "mcp<2"` 即可恢复正常连接。

### 3. 提示词引导对齐
为了让 `gsm8k` 测试集顺利触发自定义的 MCP 工具，需要在 `eval_mcp_agent.py` 中强制修改系统提示词：
```python
kwargs={
    'system_prompt': 'You are a helpful assistant with access to MCP tools. Use the `add` tool to calculate math problems.'
}
```

---

## 📈 评测结果解读指南

在 EvalScope Dashboard 中，重点关注以下三个层面：

1. **宏观指标**：查看 `Tool Call Success Rate`（工具调用成功率）和总体的 Task Pass Rate。
2. **执行轨迹 (Trace)**：进入单模型预测详情，查看大模型是否在第一步思考后，准确地发起了 `add` 工具调用，以及每次调用消耗的 Token 和耗时。
3. **诊断报告**：如果失败，查看是由于“参数解析失败”、“未调用任何工具”还是“循环超限（max_steps_exceeded）”导致的。

## 🤝 下一步迭代计划
- [ ] 增加更多自定义业务场景测试集（例如：让 Agent 调用 flomo 工具写笔记）。
- [ ] 对比不同大模型（如 GPT-4o、Qwen-Max）在 MCP 工具调用上的表现差异。
- [ ] 增加多轮对话评测（Multi-turn MCP Use）。
```

---

### 💡 接下来如何用它上传 GitHub？

如果你想把这份文档和代码一起推送到 GitHub，可以在终端执行：

```zsh
# 确保你在 mcp_py_demo 目录下
git add README.md
git commit -m "docs: add README with EvalScope integration and troubleshooting"
git push
```

这份 README 逻辑清晰，特别是**“踩坑记录”**那部分，在技术社区里非常受欢迎，因为它能帮其他开发者省去大量排错的时间。