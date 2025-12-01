import aiohttp
from app.Config import ENV_PROJECT


class AsyncRequest:

    def __init__(self):
        self.session = aiohttp.ClientSession()

    async def get_request(self, endpoint, headers: dict = {}):
        headers["auth"] = ENV_PROJECT.SECRET_KEY
        async with self.session.get(endpoint, headers=headers) as response:
            # response.raise_for_status()
            return await response.json()

    async def get_request_no_auth(self, endpoint, headers):
        async with self.session.get(endpoint, headers=headers) as response:
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "")
            if "application/json" in content_type:
                return await response.json()
            elif "text/plain" in content_type:
                return await response.text()
            elif (
                "application/octet-stream" in content_type or "image/jpeg" in content_type
            ):
                return await response.read()
            else:
                raise ValueError(f"Unexpected response type: {content_type}")

    async def post(self, endpoint, headers, payload):
        dict(headers)["auth"] = ENV_PROJECT.SECRET_KEY
        async with self.session.post(endpoint, headers=headers, data=payload) as response:
            response.raise_for_status()
            return await response.json()

    async def post_form_data(self, endpoint, payload):
        headers = {"auth": ENV_PROJECT.SECRET_KEY}
        async with self.session.post(endpoint, data=payload, headers=headers) as response:
            response.raise_for_status()
            return await response.json()

areq = AsyncRequest()
