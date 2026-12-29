import json
from openai import OpenAI
from sqlalchemy.orm import Session
from .config import settings
from .airline_tools import lookup_booking, flight_status, policy_lookup, create_service_request

SYSTEM_PROMPT = '''
You are SkyAssist, a helpful airline customer-service assistant.
Be calm, concise, empathetic, and transparent. You are operating in a DEMO environment.
Use tools for booking, flight status, and policy questions rather than inventing answers.
Never claim to have changed, cancelled, refunded, rebooked, or issued a ticket.
You may create a local demo support request only when the customer asks for follow-up or escalation.
Ask for only the minimum information needed. Do not request payment-card numbers, passwords,
government IDs, or sensitive personal information. Demo records are fictional.
When policy details are missing or uncertain, say so and recommend an airline representative.
'''

TOOL_DEFS = [
    {"type": "function", "function": {"name": "lookup_booking", "description": "Look up a fictional demo booking by reservation reference.", "parameters": {"type": "object", "properties": {"reference": {"type": "string"}}, "required": ["reference"]}}},
    {"type": "function", "function": {"name": "flight_status", "description": "Check a fictional demo flight status.", "parameters": {"type": "object", "properties": {"flight_number": {"type": "string"}}, "required": ["flight_number"]}}},
    {"type": "function", "function": {"name": "policy_lookup", "description": "Retrieve an approved demo policy for baggage, refund, cancellation, loyalty, or pets.", "parameters": {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]}}},
    {"type": "function", "function": {"name": "create_service_request", "description": "Create a local demo customer support request. Use only when the customer requests follow-up or escalation.", "parameters": {"type": "object", "properties": {"category": {"type": "string"}, "description": {"type": "string"}}, "required": ["category", "description"]}}},
]


def generate_reply(db: Session, history: list[dict]) -> tuple[str, list[str]]:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add your key to the .env file and restart the containers.")
    client = OpenAI(api_key=settings.openai_api_key)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-16:]
    used = []

    for _ in range(4):
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=TOOL_DEFS,
            tool_choice="auto",
            temperature=0.2,
        )
        assistant_message = response.choices[0].message
        if not assistant_message.tool_calls:
            return assistant_message.content or "I'm sorry, I couldn't generate a response. Please try again.", used

        messages.append(assistant_message)
        for call in assistant_message.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments or "{}")
            if name == "lookup_booking":
                result = lookup_booking(args["reference"])
            elif name == "flight_status":
                result = flight_status(args["flight_number"])
            elif name == "policy_lookup":
                result = policy_lookup(args["topic"])
            elif name == "create_service_request":
                result = create_service_request(db, args["category"], args["description"])
            else:
                result = {"error": "Unsupported tool"}
            used.append(name)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    return "I couldn't complete that request in one pass. Please try again or ask for a human representative.", used
