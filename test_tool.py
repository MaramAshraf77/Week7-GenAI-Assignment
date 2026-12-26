import os
import json

from groq import Groq
from dotenv import load_dotenv
from tools import TOOLS, execute_tool


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"


messages = [
    {
        "role": "system",
        "content": (
            "You are a professional Digital Twin. "
            "Use tools to retrieve professional information. "
            "Never invent personal information."
        )
    },
    {
        "role": "user",
        "content": "What is your educational background?"
    }
]


# 1. Send the first request to the LLM
response = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    tools=TOOLS,
    tool_choice="auto"
)


# 2. Extract the assistant message
message = response.choices[0].message


# 3. Check for requested tools
if message.tool_calls:

    messages.append(message)

    for tool_call in message.tool_calls:

        tool_name = tool_call.function.name
        arguments = tool_call.function.arguments

        print("Tool ID:", tool_call.id)
        print("Tool Name:", tool_name)
        print("Arguments:", arguments)

        # 4. Execute the requested tool
        result = execute_tool(tool_name, arguments)

        print("Tool Result:", result)

        # 5. Add the tool result to messages
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(
                result,
                ensure_ascii=False
            )
        })

    # 6. Send the updated conversation to the LLM
    final_response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="none"
    )

    # 7. Display the final answer
    print(
        "Final Answer:",
        final_response.choices[0].message.content
    )

else:

    print("Direct Answer:", message.content)