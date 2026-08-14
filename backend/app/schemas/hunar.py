from pydantic import BaseModel


class CreateCallRequest(BaseModel):
    agent_id: str
    callee_name: str
    mobile_number: str
    custom_data: dict[str, str]