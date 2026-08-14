from pydantic import BaseModel


class StartScreeningRequest(BaseModel):
    custom_data: dict[str, str]