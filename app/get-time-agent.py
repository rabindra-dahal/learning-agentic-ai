import json
from datetime import datetime
from openai import OpenAI

client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

# 1. Actual Python function
def get_time():
    return json.dumps({"time": datetime.now().strftime("%H:%M:%S")})

# 2. Explicit JSON tool schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Returns the current local time.",
        "parameters": {"type": "object", "properties": {}}
    }
}]

# 3. Agent loop
messages = [{"role": "user", "content": "What time is it right now? /no_think"}]

while True:
    res = client.chat.completions.create(
        model="local-model",
        messages=messages,
        tools=tools,
        temperature=0.3  # Makes tool calling reliable and consistent
    )
    msg = res.choices[0].message
    messages.append(msg)

    if not msg.tool_calls:
        print(msg.content)
        break

    # Handle ALL tool calls, not just [0]
    for tool_call in msg.tool_calls:
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": get_time()
        })
