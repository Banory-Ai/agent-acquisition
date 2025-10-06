# bricks/mail/main.py
from fastapi import FastAPI, HTTPException, Body
import httpx
from typing import Dict

app = FastAPI()

PLUNK_API_URL = "https://api.useplunk.com/v1/send"

@app.post("/send")  # <-- ON SIMPLIFIE L'URL ICI !
async def send_plunk_email(
    payload: Dict = Body(...)
):
    """
    Reçoit une requête pour envoyer un email via Plunk.
    Le payload doit contenir: to, subject, body, et api_key.
    """
    to = payload.get("to")
    subject = payload.get("subject")
    body = payload.get("body")
    api_key = payload.get("api_key")

    if not all([to, subject, body, api_key]):
        raise HTTPException(status_code=400, detail="Missing required fields")

    headers = {"Authorization": f"Bearer {api_key}"}
    data = {"to": to, "subject": subject, "body": body}
    
    async with httpx.AsyncClient() as client:
        try:
            r = await client.post(PLUNK_API_URL, headers=headers, json=data)
            r.raise_for_status()
            return {"status": "success", "response": r.json()}
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=f"Plunk API Error: {e.response.text}")