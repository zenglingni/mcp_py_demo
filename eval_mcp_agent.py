import os
from dotenv import load_dotenv
from evalscope import TaskConfig, run_task
from evalscope.api.agent import NativeAgentConfig
from evalscope.api.agent.mcp import MCPServerConfigHTTP

load_dotenv()

task_config = TaskConfig(
    model='deepseek-chat',
    api_url=os.getenv('DEEPSEEK_BASE_URL'),
    api_key=os.getenv('DEEPSEEK_API_KEY'),
    eval_type='openai_api',
    
    # 评测数据集
    datasets=['gsm8k'],
    limit=5,
    
    generation_config={'parallel_tool_calls': True},
    
    agent_config=NativeAgentConfig(
        strategy='function_calling',
        
        # 👇 关键修改 1：环境切换到 local
        environment='local', 
        
        # 👇 关键修改 2：删除了 environment_extra 里的 Docker 镜像配置
        
        max_steps=10,
        validate_tool_arguments=True,
        
        # 连接你的本地 MCP 服务
        mcp_servers=[
            MCPServerConfigHTTP(
                name='local-mcp',
                url='http://127.0.0.1:8002/mcp',
            ),
        ],
        
        kwargs={
            # 👇 关键修改 3：修改系统提示词，引导模型使用你的工具
            'system_prompt': (
                "You are a helpful assistant with access to MCP tools. "
                "Use the `add` tool to calculate math problems."
            )
        },
    ),
)

run_task(task_config)