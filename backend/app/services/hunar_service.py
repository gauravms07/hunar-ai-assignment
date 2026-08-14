import httpx

from app.core.config import settings


class HunarService:
    async def list_agents(self):
        headers = {
            "X-API-Key": settings.HUNAR_API_KEY
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{settings.HUNAR_BASE_URL}/agents/",
                headers=headers,
                params={"page_size": 100},
            )

            response.raise_for_status()
            data = response.json()

        return data.get("results", [])

    async def get_call(self, call_id: str):
        headers = {
            "X-API-Key": settings.HUNAR_API_KEY
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{settings.HUNAR_BASE_URL}/calls/{call_id}/",
                headers=headers,
            )

            response.raise_for_status()
            return response.json()

    async def create_call(
        self,
        agent_id: str,
        callee_name: str,
        mobile_number: str,
        custom_data: dict,
    ):
        headers = {
            "X-API-Key": settings.HUNAR_API_KEY,
            "Content-Type": "application/json",
        }

        payload = {
            "agent_id": agent_id,
            "callee_name": callee_name,
            "mobile_number": mobile_number,
            "custom_data": custom_data,
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{settings.HUNAR_BASE_URL}/calls/",
                headers=headers,
                json=payload,
            )

            print("Hunar status:", response.status_code)
            print("Hunar response:", response.text)
            
            response.raise_for_status()
            return response.json()

