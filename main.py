
import json

from ollama import chat
from tools import check_vpn_status, check_server_status,get_ticket_details


MODEL = "qwen3:4b"
MAX_STEPS = 5

available_tools = {
    "check_vpn_status": check_vpn_status,
    "check_server_status": check_server_status,
    "get_ticket_details" : get_ticket_details
}

SYSTEM_PROMPT = """
You are an IT helpdesk agent.

You can investigate infrastructure problems
using the available tools.

Rules:
- Use tools when checking system or server status.
- Use the ticket lookup tool for ticket-related queries.
- Never invent server status or ticket information.
- Explain tool results clearly.
- If information is unavailable, acknowledge it.
- Escalate problems you cannot resolve.
"""


def run_agent(question: str) -> str:

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": question
        }
    ]

    for step in range(MAX_STEPS):

        print(f"\n[Agent] Step {step + 1}")

        response = chat(
            model=MODEL,
            messages=messages,
            tools=list(available_tools.values())
        )

        messages.append(response.message)

        if not response.message.tool_calls:
            return response.message.content

        for tool_call in response.message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            print(f"[Tool] {tool_name}")
            print(f"[Arguments] {arguments}")

            function = available_tools.get(tool_name)

            if function is None:
                result = {"error": "Unknown tool"}
            else:
                try:
                    result = function(**arguments)
                except (TypeError, ValueError) as error:
                    result = {"error": str(error)}

            print(f"[Result] {result}")

            messages.append({
                "role": "tool",
                "tool_name": tool_name,
                "content": json.dumps(result)
            })

    return "Unable to complete the request. Please escalate."


if __name__ == "__main__":
    question = input("You: ")

    answer = run_agent(question)

    print(f"\nAgent: {answer}")
