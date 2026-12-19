"""Agent conversationnel pour découvrir et gérer les événements du campus."""

import asyncio
import os
from typing import Annotated, Any

import requests
from agent_framework import Agent
from agent_framework.exceptions import ChatClientException
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv
from pydantic import Field

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")
REQUEST_TIMEOUT = 10


def _request_json(method: str, path: str, **kwargs: Any) -> Any:
    """Envoie une requête au backend et renvoie son contenu JSON."""
    response = requests.request(
        method,
        f"{BACKEND_URL}{path}",
        timeout=REQUEST_TIMEOUT,
        **kwargs,
    )
    response.raise_for_status()
    return response.json()


def get_events() -> str:
    """Retrieve all available campus events, including dates, venues, and capacity."""
    try:
        events = _request_json("GET", "/events")
    except (requests.RequestException, ValueError) as error:
        return f"Error fetching events: {error}"

    if not events:
        return "No events are currently available."

    result = f"Found {len(events)} events:\n\n"
    for event in events:
        result += f"• {event['name']} (ID: {event['event_id']})\n"
        result += f"  📅 {event['date']} at {event['time']}\n"
        result += f"  📍 {event['venue']}\n"
        result += (
            f"  👥 {len(event.get('participants', []))}/"
            f"{event['max_participants']} registered\n\n"
        )
    return result.strip()


def get_event_details(
    event_id: Annotated[str, Field(description="Event identifier")],
) -> str:
    """Get an event's description, schedule, venue, and remaining capacity."""
    try:
        event = _request_json("GET", f"/events/{event_id}")
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            return f"Event '{event_id}' not found. Use get_events() to see available events."
        return f"Error fetching event details: {error}"
    except (requests.RequestException, ValueError) as error:
        return f"Error fetching event details: {error}"

    participants_count = len(event.get("participants", []))
    result = (
        f"📋 {event['name']}\n\n"
        f"Description: {event['description']}\n"
        f"📅 When: {event['date']} at {event['time']}\n"
        f"📍 Where: {event['venue']}\n"
        f"👥 Capacity: {participants_count}/{event['max_participants']}\n"
    )
    if participants_count >= event["max_participants"]:
        return f"{result}\n⚠️ Event is FULL"
    return f"{result}\n✅ {event['max_participants'] - participants_count} spots available"


def register_for_event(
    student_id: Annotated[str, Field(description="Unique student ID")],
    event_id: Annotated[str, Field(description="Event identifier")],
    student_name: Annotated[str, Field(description="Student's full name")],
) -> str:
    """Register a student and return confirmation or the reason for failure."""
    try:
        result = _request_json(
            "POST",
            f"/events/{event_id}/register",
            json={"student_id": student_id, "student_name": student_name},
        )
    except (requests.RequestException, ValueError) as error:
        return f"Error during registration: {error}"

    if not result.get("success"):
        return f"❌ Registration failed: {result.get('message', 'Unknown error')}"

    details = result.get("event_details", {})
    return (
        f"✅ Successfully registered {student_name} for "
        f"{details.get('event_name', 'event')}!\n\n"
        f"📅 Date: {details.get('date', 'TBD')}\n"
        f"⏰ Time: {details.get('time', 'TBD')}\n"
        f"📍 Venue: {details.get('venue', 'TBD')}\n"
        f"👥 Registered participants: {details.get('participants_count', '?')}"
    )


def get_event_participants(
    event_id: Annotated[str, Field(description="Event identifier")],
) -> str:
    """List the students registered for a campus event."""
    try:
        data = _request_json("GET", f"/events/{event_id}/participants")
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            return f"Event '{event_id}' not found."
        return f"Error fetching participants: {error}"
    except (requests.RequestException, ValueError) as error:
        return f"Error fetching participants: {error}"

    event_name = data.get("event_name", "Event")
    participants = data.get("participants", [])
    participant_count = data.get("participant_count", len(participants))
    if participant_count == 0:
        return f"No one has registered for {event_name} yet."

    result = f"📊 {event_name} Registrations\n\n"
    result += f"Total participants: {participant_count}\n\nRegistered students:\n"
    for index, student_id in enumerate(participants, 1):
        result += f"{index}. {student_id}\n"
    return result.strip()


AGENT_INSTRUCTIONS = """
You are a helpful campus event management assistant at an engineering college.

Your capabilities:
- Browse campus events using get_events()
- Get details about an event using get_event_details()
- Register students using register_for_event()
- View registered participants using get_event_participants()

Guidelines:
- Be friendly and concise (under 50 words).
- Include specific details from tool results, such as event names, dates, and venues.
- Ask for missing information before calling tools; do not guess.
- Confirm successful actions with details.
"""


def build_agent() -> Agent:
    """Create the campus event agent using xAI and the configured backend."""
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set the XAI_API_KEY environment variable before starting the agent.")
    if not BACKEND_URL:
        raise RuntimeError("Set the BACKEND_URL environment variable before starting the agent.")

    chat_client = OpenAIChatClient(
        model="grok-4.7",
        api_key=api_key,
        base_url="https://api.x.ai/v1",
    )
    return Agent(
        client=chat_client,
        instructions=AGENT_INSTRUCTIONS,
        tools=[
            get_events,
            get_event_details,
            register_for_event,
            get_event_participants,
        ],
    )


async def interactive_chat(agent: Agent) -> None:
    """Run an interactive chat while preserving context across turns."""
    session = agent.create_session()
    print("CAMPUS EVENT AGENT - Interactive Chat")
    print("Type your message (or 'quit' to exit)\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"quit", "exit", "q"}:
            print("\nGoodbye!")
            return
        if not user_input:
            continue

        try:
            response = await agent.run(user_input, session=session)
        except ChatClientException as error:
            cause = error.__cause__
            details = getattr(cause, "body", None)
            if details is None:
                details = getattr(getattr(cause, "response", None), "text", None)
            if details:
                print(f"\nDétail de l'API: {details}")
            raise
        print(f"\nAgent: {response.text}\n")


def main() -> None:
    """Build the agent and start the interactive chat."""
    agent = build_agent()
    asyncio.run(interactive_chat(agent))


if __name__ == "__main__":
    main()
