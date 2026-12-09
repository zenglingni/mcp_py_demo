import os
import subprocess
from dotenv import load_dotenv

load_dotenv()

# 定义命令和参数列表
cmd = [
    "evalscope", "perf",
    "--model", "deepseek-chat",
    "--url", "https://api.deepseek.com/v1/chat/completions",
    "--api", "openai",
    "--api-key", os.getenv("DEEPSEEK_API_KEY"),
    "--dataset", "custom",
    "--dataset-path", "./multi_turn_data.jsonl",
    "--parallel", "1", "2", "4",          
    "--number", "10", "20", "40",         
    "--stream",  # ✅ 注意这里：只写 "--stream"，千万不要加 "true"
    "--log-every-n-query", "5",
]

# 执行命令
subprocess.run(cmd)