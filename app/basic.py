import json
from openai import OpenAI
from helpers import get_weather_real_time

client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",
)

MODEL_ID = "local-model"  # LM Studio automatically uses whichever model is loaded
FUNCTION_NAME = "get_weather_real_time"

TOOL_MAP = {
    FUNCTION_NAME: get_weather_real_time,
}

tools = [
    {
        "type": "function",
        "function": {
            "name": FUNCTION_NAME,
            "description": "Return current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"}
                },
                "required": ["city"],
            },
        },
    }
]

messages = [{"role": "user", "content": "What is the weather in Butwal right now?"}]

first = client.chat.completions.create(
    model=MODEL_ID,
    messages=messages,
    tools=tools,
    temperature=0.2,
)

reply = first.choices[0].message
messages.append(reply)

if reply.tool_calls:
    for call in reply.tool_calls:
        args = json.loads(call.function.arguments)
        func = TOOL_MAP.get(call.function.name)
        if func is None:
            result = f"Unknown tool: {call.function.name}"
        else:
            result = str(func(**args))
        print(f"Tool called: {call.function.name}({args}) -> {result}")
        messages.append(
            {
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            }
        )

    final = client.chat.completions.create(
        model=MODEL_ID,
        messages=messages,
        temperature=0.2,
    )
    print("\nAgent:", final.choices[0].message.content)
else:
    print("\nAgent:", reply.content)
