
from pydantic import ValidationError
from models import AgentResponse


data = {
    "category": "server",
    "answer": "The database is offline.",
    "requires_escalation": True,
    "priority": "critical",
    "ticket_id": "INC002",
    "next_steps": [
        "Contact the database team."
    ]
}

try:
    response = AgentResponse.model_validate(data)

    print("Validation successful")
    print(response.model_dump_json(indent=4))

except ValidationError as error:
    print("Validation failed")
    print(error)
