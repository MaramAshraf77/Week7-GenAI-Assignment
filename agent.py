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

MAX_ITERATIONS = 5

SYSTEM_PROMPT = """
You are a professional Digital Twin.

You have access to two tools:

1. lookup_profile:
   Retrieve professional information about
   the profile owner.

2. request_notification:
   Request a notification to the profile owner.

Instructions:

- Use lookup_profile when answering questions
  about professional information.

- Never invent personal information.

- If information is unavailable, say so.

- Use request_notification only when the user
  explicitly requests a notification.

- If a notification is simulated, clearly
  tell the user that it was simulated.

- Never claim a real notification was sent
  when the tool reports a simulation.

- Answer professionally and concisely.
"""


def run_agent(user_message):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    # Manual Agent Loop
    for iteration in range(MAX_ITERATIONS):

        print(f"\n--- Iteration {iteration + 1} ---")

        # 1. Call the LLM
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        # 2. Extract the assistant message
        message = response.choices[0].message

        # 3. Check if the LLM has a final answer
        if not message.tool_calls:

            return message.content

        # 4. Save the assistant's tool requests
        messages.append(message)

        # 5. Execute all requested tools
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            print("Requested Tool:", tool_name)
            print("Arguments:", arguments)

            result = execute_tool(
                tool_name,
                arguments
            )

            print("Tool Result:", result)

            # 6. Append the tool result
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    # Safety stopping condition
    return "Maximum agent iterations reached."