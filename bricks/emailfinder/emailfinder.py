import httpx, os
from fastapi import FastAPI
app = FastAPI()
HUNTER_KEY = os.getenv("HUNTER_KEY")
@app.post("/email/find")
def find(first: str, last: str, domain: str):
    url = f"https://api.hunter.io/v2/email-finder?domain={domain}&first_name={first}&last_name={last}&api_key={HUNTER_KEY}"
    r = httpx.get(url).json()
    return {"email": r["data"]["email"], "score": r["data"]["score"]}