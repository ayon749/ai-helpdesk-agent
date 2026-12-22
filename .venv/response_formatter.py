
from ollama import chat
from pydantic import ValidationError

from models import AgentResponse


MODEL = "qwen3:4b"


def format_response(
    question: str,
    agent_answer: str
) -> AgentResponse:

    response = chat(
        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": """
                Convert the supplied helpdesk answer
                into the required structured format.

                Preserve the original facts.
                Do not invent information.
                Do not claim actions were completed
                unless the answer confirms them.

                Return only the structured response.
                """
            },
            {
                "role": "user",
                "content": f"""
                Original question:
                {question}

                Helpdesk answer:
                {agent_answer}
                """
            }
        ],

        format=AgentResponse.model_json_schema(),

        options={
            "temperature": 0
        }
    )

    return AgentResponse.model_validate_json(
        response.message.content
    )
