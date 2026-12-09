import json

with open("trace.jsonl", "r", encoding="utf-8") as f:
    for idx, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            print(json.dumps(obj, indent=2))
        except Exception as e:
            print(f"第 {idx} 行解析错误: {e}")
