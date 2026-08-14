from pydantic import BaseModel


class JobCreate(BaseModel):
    title: str
    description: str
    hunar_agent_id: str
    hunar_agent_name: str