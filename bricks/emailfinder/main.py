# bricks/emailfinder/main.py
from fastapi import FastAPI, HTTPException, Body
import httpx
from typing import Dict

app = FastAPI()

@app.post("/find")  # <-- On s'assure que l'URL est simple: /find
async def find_email(payload: Dict = Body(...)):
    first = payload.get("first")
    last = payload.get("last")
    domain = payload.get("domain")
    api_key = payload.get("api_key")

    if not all([first, last, domain, api_key]):
        raise HTTPException(status_code=400, detail="Missing required fields")

    url = "https://api.hunter.io/v2/email-finder"
    params = {
        "domain": domain,
        "first_name": first,
        "last_name": last,
        "api_key": api_key
    }
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()
            if data.get("data", {}).get("email"):
                return {"success": True, "email": data["data"]["email"], "score": data["data"]["score"]}
            else:
                return {"success": False, "email": None, "score": 0}
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=f"Hunter API Error: {e.response.text}")