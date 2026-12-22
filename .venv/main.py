
import json

from ollama import chat
from tools import check_vpn_status, check_server_status,get_ticket_details

from response_formatter import format_response
from pydantic import ValidationError

from memory import ConversationMemory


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
- Use conversation history to understand follow-up questions.
- Use previous messages to resolve references to tickets
  and services.
- Use tools to verify current system and server status.
- Use the ticket lookup tool for ticket details.
- Do not assume historical status information is still current.
- Never invent ticket or infrastructure information.
- Include relevant ticket IDs and service names in answers.
- Explain tool results clearly.
- Escalate problems you cannot resolve.
"""


def run_agent(
        question: str,
        history: list[dict] | None = None      
        ) -> str:

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": question
    })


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

    memory = ConversationMemory()

    session_id = input("Enter session ID: ").strip()

    if not session_id:
        session_id = "default"

    print(f"\nSession: {session_id}")
    print("Type /exit to quit.")
    print("Type /reset to clear conversation history.")

    try:

        while True:

            question = input("\nYou: ").strip()

            if question.lower() == "/exit":
                break
            if question.lower() == "/switch":
                session_id = input("Enter session ID: ").strip()
                print(f"\nSwitch to Session: {session_id}")
                print("Type /exit to quit.")
                print("Type /reset to clear conversation history.")
                continue
            if question.lower() == "/history":
              history =  memory.get_history(session_id)
              if not history:
                print("No conversation history found.")

              for message in history:
                print(f"{message['role'].upper()}: {message['content']}")

                continue

            if question.lower() == "/reset":

                memory.clear_session(session_id)

                print("Conversation history cleared.")
                continue

            if not question:
                continue

            # 1. Load conversation history
            history = memory.get_history(
                session_id,
                limit=6
            )

            print(
                f"[Memory] Loaded {len(history)} messages"
            )

            # 2. Run agent with history
            answer = run_agent(
                question,
                history
            )

            # 3. Generate structured response
            try:

                result = format_response(
                    question,
                    answer
                )

                print("\n[Structured Response]")

                print(
                    result.model_dump_json(indent=4)
                )

            except ValidationError as error:

                print("Structured validation failed.")
                print(error)
                print(f"\nAgent: {answer}")

            # 4. Save conversation
            memory.add_turn(
                session_id,
                question,
                answer
            )

    finally:

        memory.close()


