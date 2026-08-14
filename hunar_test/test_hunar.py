import os
import json
import uuid
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.voice.hunar.ai/external/v1"
API_KEY = os.getenv("HUNAR_API_KEY")

if not API_KEY:
    raise RuntimeError("HUNAR_API_KEY is missing from .env")

HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}


def safe_request(method, url, **kwargs):
    response = requests.request(
        method,
        url,
        headers=HEADERS,
        timeout=30,
        **kwargs
    )

    if response.ok:
        return response.json()

    print(f"\nRequest failed: HTTP {response.status_code}")

    try:
        error = response.json()
        print(error.get("message", "Unknown API error"))

        for detail in error.get("details", []):
            field = detail.get("field_name", "unknown")
            message = detail.get("error_msg", "")
            print(f"  {field}: {message}")

    except ValueError:
        print(response.text)

    return None


def list_agents():
    data = safe_request(
        "GET",
        f"{BASE_URL}/agents/",
        params={"page_size": 100}
    )

    if not data:
        return []

    agents = data.get("results", [])

    print(f"\nFound {len(agents)} agents\n")

    for index, agent in enumerate(agents, start=1):
        print(
            f"{index}. "
            f"{agent.get('name', 'Unnamed Agent')} | "
            f"Language: {agent.get('language')} | "
            f"Status: {agent.get('status')} | "
            f"ID: {agent.get('id')}"
        )

    return agents


def get_agent(agent_id):
    agent = safe_request(
        "GET",
        f"{BASE_URL}/agents/{agent_id}/"
    )

    if not agent:
        return None

    # Deliberately expose only integration metadata.
    safe_metadata = {
        "id": agent.get("id"),
        "name": agent.get("name"),
        "language": agent.get("language"),
        "status": agent.get("status"),
        "custom_variables": agent.get("custom_variables", []),
        "required_variables": agent.get("required_variables", []),
        "result_variables": agent.get("result_variables", [])
    }

    print("\nAgent integration metadata:")
    print(json.dumps(safe_metadata, indent=2))

    return agent

# def list_numbers():
#     data = safe_request(
#         "GET",
#         f"{BASE_URL}/numbers/",
#         params={"page_size": 100}
#     )

#     if not data:
#         return

#     print("\nOrganisation phone-number availability:")

#     for number in data.get("results", []):
#         print({
#             "allowed_countries": number.get("allowed_countries"),
#             "country_code": number.get("country_code"),
#             "is_default": number.get("is_default"),
#             "is_validated": number.get("is_validated"),
#             "provider": number.get("provider")
#         })

def list_numbers():
    response = requests.get(
        f"{BASE_URL}/numbers/",
        headers=HEADERS,
        params={"page": 1, "page_size": 20},
        timeout=30
    )

    print("HTTP status:", response.status_code)

    try:
        data = response.json()
    except ValueError:
        print("Non-JSON response")
        print(response.text)
        return

    print("Response keys:", list(data.keys()))

    if "count" in data:
        print("Number count:", data["count"])

    results = data.get("results")

    if results is None:
        print("No 'results' field returned.")
        return

    print("Results length:", len(results))

    for number in results:
        print({
            "allowed_countries": number.get("allowed_countries"),
            "country_code": number.get("country_code"),
            "is_default": number.get("is_default"),
            "is_validated": number.get("is_validated"),
            "provider": number.get("provider")
        })

def create_call(agent, callee_name, mobile_number):
    custom_variables = agent.get("custom_variables", [])

    custom_data = {}

    if custom_variables:
        print("\nThis agent requires custom data.")

        for variable in custom_variables:
            value = input(f"{variable}: ").strip()
            custom_data[variable] = value

    payload = {
        "agent_id": agent["id"],
        "callee_name": callee_name,
        "mobile_number": mobile_number,
        "custom_data": custom_data,
        "request_id": f"assignment-test-{uuid.uuid4()}"
    }

    call = safe_request(
        "POST",
        f"{BASE_URL}/calls/",
        json=payload
    )

    if not call:
        return None

    print("\nCall created successfully.")

    print(
        json.dumps(
            {
                "id": call.get("id"),
                "status": call.get("status"),
                "lifecycle_status": call.get("lifecycle_status"),
                "request_id": call.get("request_id")
            },
            indent=2
        )
    )

    return call


def get_call(call_id):
    call = safe_request(
        "GET",
        f"{BASE_URL}/calls/{call_id}/"
    )

    if not call:
        return None

    # Do not print result/transcript automatically.
    safe_call = {
        "id": call.get("id"),
        "status": call.get("status"),
        "lifecycle_status": call.get("lifecycle_status"),
        "duration_seconds": call.get("duration_seconds"),
        "engagement_status": call.get("engagement_status"),
        "answered_by": call.get("answered_by"),
        "call_ended_by": call.get("call_ended_by"),
        "retry_count": call.get("retry_count"),
        "retries_left": call.get("retries_left"),
        "started_at": call.get("started_at"),
        "ended_at": call.get("ended_at"),
        "has_result": call.get("result") is not None,
        "has_recording": bool(call.get("recording_url"))
    }

    print("\nCall status:")
    print(json.dumps(safe_call, indent=2))

    return call


def inspect_call(call_id):
    call = safe_request(
        "GET",
        f"{BASE_URL}/calls/{call_id}/"
    )

    if not call:
        return

    fields = {
        "status": call.get("status"),
        "lifecycle_status": call.get("lifecycle_status"),
        "created_at": call.get("created_at"),
        "updated_at": call.get("updated_at"),
        "started_at": call.get("started_at"),
        "ended_at": call.get("ended_at"),
        "scheduled_at": call.get("scheduled_at"),
        "next_retry_at": call.get("next_retry_at"),
        "retry_count": call.get("retry_count"),
        "retries_left": call.get("retries_left"),
        "max_retries": call.get("max_retries"),
        "from_phone_number_present": bool(call.get("from_phone_number")),
        "answered_by": call.get("answered_by"),
        "engagement_status": call.get("engagement_status"),
        "timezone": call.get("timezone"),
        "guardrails": call.get("guardrails"),
        "retry_config": call.get("retry_config")
    }

    print(json.dumps(fields, indent=2))

def main():
    inspect_call("d3dd1c18-c506-4430-9ea8-21573b320462")
    # agents = list_agents()

    # if not agents:
    #     print("No agents available.")
    #     return

    # print("\nChoose the screening agent you want to test.")
    # choice = int(input("Agent number: ").strip())

    # if choice < 1 or choice > len(agents):
    #     raise ValueError("Invalid agent selection.")

    # selected_agent = agents[choice - 1]

    # agent = get_agent(selected_agent["id"])

    # if not agent:
    #     return

    # list_numbers()

    # get_call("d3dd1c18-c506-4430-9ea8-21573b320462")

    # print("\n--- Test Call ---")

    # callee_name = input("Your name: ").strip()
    # mobile_number = input(
    #     "Your phone number in international format (+91...): "
    # ).strip()

    # confirm = input(
    #     "\nThis will place a real voice call. Continue? (yes/no): "
    # ).strip().lower()

    # if confirm != "yes":
    #     print("Call cancelled.")
    #     return

    # call = create_call(
    #     agent=agent,
    #     callee_name=callee_name,
    #     mobile_number=mobile_number
    # )

    # if not call:
    #     return

    # print(
    #     "\nAfter the call finishes, rerun the program or use the "
    #     "call ID below to fetch its status:"
    # )

    # print(call["id"])


if __name__ == "__main__":
    main()