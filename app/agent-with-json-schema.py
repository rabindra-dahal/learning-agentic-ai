# pip install openai

import json
import os
from datetime import datetime
from openai import OpenAI

# 1. Connect to LM Studio's local server
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",  # Required by SDK, ignored by LM Studio
)

# 2. Define actual Python functions (the agent's "hands")
def get_current_time() -> str:
    """Returns the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def list_files(folder_path: str = ".") -> str:
    """Lists all files and folders in a given directory."""
    try:
        items = os.listdir(folder_path)
        return json.dumps(items)
    except Exception as e:
        return f"Error: {str(e)}"

# Map tool names to Python functions so we can execute them dynamically
AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "list_files": list_files,
}

# 3. Describe the tools in JSON Schema so the LLM knows how to call them
tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files inside a local directory path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "folder_path": {
                        "type": "string",
                        "description": "The folder path to inspect, e.g. '.' for current folder.",
                    }
                },
                "required": ["folder_path"],
            },
        },
    },
]

# 4. The Core Agent Loop (Think -> Act -> Observe -> Repeat)
def run_agent(user_prompt: str):
    messages = [
        {
            "role": "system",
            "content": "You are a helpful local AI assistant. Use your tools whenever needed to answer accurately.",
        },
        {"role": "user", "content": user_prompt},
    ]

    print(f"\nUser: {user_prompt}\n")

    while True:
        # Ask the LLM what to do next
        response = client.chat.completions.create(
            model="local-model",  # LM Studio automatically uses whichever model is loaded
            messages=messages,
            tools=tool_schemas,
            temperature=0.2,
        )

        message = response.choices[0].message
        messages.append(message)  # Save assistant's response/tool request to history

        # If the model didn't call any tools, we have our final answer!
        if not message.tool_calls:
            print(f"Agent: {message.content}")
            break

        # Otherwise, execute each tool the model requested
        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")

            print(f"  [Tool Call] Calling '{func_name}' with args: {func_args}")

            # Run the local Python function
            tool_function = AVAILABLE_TOOLS.get(func_name)
            result = tool_function(**func_args) if tool_function else "Unknown tool"

            print(f"  [Tool Result] {result}\n")

            # Feed the observation back into the conversation history
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

if __name__ == "__main__":
    run_agent("What time is it right now, and what files are in my current folder?")
