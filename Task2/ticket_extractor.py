
from pydantic import BaseModel, Field, ValidationError
from unittest.mock import patch

import ollama
import json


class TicketInfo(BaseModel):
    customer_name: str
    product: str
    issue_type: str
    urgency: int = Field(ge=1, le=5)
    summary: str


ticket = TicketInfo(
    customer_name="Arun",
    product="Laptop",
    issue_type="Power issue",
    urgency=5,
    summary="Laptop is not turning on"
)


tickets = [
    "My name is Arun. My laptop is not turning on.",
    "Priya here. My mobile screen is broken. Please fix it urgently.",
    "I am Ravi. My headphones are not connecting through Bluetooth.",
    "My name is Divya. The printer is showing an error while printing.",
    "This is Karthik. My keyboard keys are not working properly."
]


def extract_ticket(ticket_text, error_feedback=None):

    messages = [
        {
            "role": "system",
            "content": "Extract customer support ticket details. Return only valid JSON with customer_name, product, issue_type, urgency, and summary. Urgency must be an integer between 1 and 5."
        },
        {
            "role": "user",
            "content": ticket_text
        }
    ]

    if error_feedback:
        messages.append({
            "role": "user",
            "content": f"Your previous response failed validation. Fix these errors and return corrected JSON: {error_feedback}"
        })

    response = ollama.chat(
        model="llama3.2:1b",
        messages=messages,
        format="json"
    )

    return response["message"]["content"]


def validate_ticket(ticket_json):

    ticket = TicketInfo.model_validate_json(ticket_json)

    return ticket


def extract_with_retry(ticket_text):

    error_feedback = None

    for attempt in range(1, 4):

        print(f"Attempt {attempt}")

        try:
            ticket_json = extract_ticket(
                ticket_text,
                error_feedback
            )

            ticket = validate_ticket(ticket_json)

            print("Success!")
            return ticket

        except ValidationError as error:
            print("Validation error:", error)
            error_feedback = str(error)

    return {
        "success": False,
        "message": "Failed after 3 attempts"
    }


if __name__ == "__main__":

    for ticket_text in tickets:

        print("\nProcessing ticket:")
        print(ticket_text)

        result = extract_with_retry(ticket_text)

        print("Final Result:")
        print(result)

    print("\nTesting failure handling:")

    with patch(
        "__main__.extract_ticket",
        return_value='{"customer_name": "Test"}'
    ):

        result = extract_with_retry("Test customer ticket")

        print("Final Result:")
        print(result)
