import json
from datetime import datetime
from openai import OpenAI

# 1. Connect to LM Studio's local server
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

# 2. Define actual Python functions (Tools) the agent can use
def calculate_math(expression: str) -> str:
    """Evaluates a basic mathematical expression."""
    try:
        # Note: eval() is used here for simplicity; use a safe parser in production
        result = eval(expression, {"__builtins__": None}, {})
        return str(result)
    except Exception as e:
        return f"Error evaluating math: {e}"

# Map function names to actual callable functions
available_functions = {
    "calculate_math": calculate_math
}

# 3. Describe the tools in JSON Schema format for the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_math",
            "description": "Calculate a mathematical expression (e.g., '24 * 7' or '1250 / 5').",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate.",
                    }
                },
                "required": ["expression"],
            }
        }
    }
]

# 4. The Agent Loop
def run_agent(user_prompt: str):
    messages = [
        {"role": "system", "content": "You are a helpful assistant with access to tools. /no_think"},
        {"role": "user", "content": user_prompt}
    ]


    print(f"User: {user_prompt}\n")

    while True:
        # Ask the local LLM what to do next
        response = client.chat.completions.create(
            model="local-model", # LM Studio automatically uses whichever model is currently loaded
            messages=messages,
            tools=tools,
            temperature=0.3
        )

        response_message = response.choices[0].message
        messages.append(response_message)

        # Check if the LLM decided to call a tool
        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                print(f"[Agent Action] Calling '{func_name}' with args: {func_args}")

                # Execute the Python function
                function_to_call = available_functions[func_name]
                tool_output = function_to_call(**func_args)

                print(f"[Tool Output] {tool_output}\n")

                # Send the tool's output back to the LLM
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": tool_output,
                })
        else:
            # No more tools needed; print the final answer and break the loop
            print(f"Agent: {response_message.content}")
            break

if __name__ == "__main__":
    # Test with a prompt that requires using tools
    run_agent("what is 482 multiplied by 19?")
