from fastapi import FastAPI, HTTPException, Body
from typing import Dict
import httpx

app = FastAPI()

# On revient à l'API /content
BROWSERLESS_API_URL = "https://production-sfo.browserless.io/content"

@app.post("/search_company")
async def search_company(payload: Dict = Body(...)):
    keywords_payload = payload.get("keywords")
    browserless_api_key = payload.get("browserless_api_key")
    linkedin_cookie = payload.get("linkedin_cookie")

    if isinstance(keywords_payload, list) and keywords_payload:
        keywords = keywords_payload[0]
    else:
        keywords = str(keywords_payload)

    if not all([keywords, browserless_api_key, linkedin_cookie]):
        raise HTTPException(status_code=400, detail="Missing required fields")

    search_url = f"https://www.linkedin.com/search/results/companies/?keywords={keywords.strip()}"

    # Le payload pour l'API /content
    browserless_payload = {
        "url": search_url,
        "setCookies": [{
            "name": "li_at",
            "value": linkedin_cookie,
            "domain": ".linkedin.com"
        }]
    }

    # L'API /content attend le token dans les paramètres d'URL
    url_with_token = f"{BROWSERLESS_API_URL}?token={browserless_api_key}"

    headers = {"Content-Type": "application/json"}

    async with httpx.AsyncClient(timeout=90.0) as client:
        try:
            response = await client.post(url_with_token, headers=headers, json=browserless_payload)
            response.raise_for_status()
            
            # La réponse est directement le HTML
            html_content = response.text
            
            if "Sign in" in html_content or "Login" in html_content:
                return {"success": False, "error": "Redirected to login page. Cookie is likely invalid."}
            
            return {"success": True, "html": html_content}

        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"Browserless /content API Error: {e.response.text}"}
        except Exception as e:
            return {"success": False, "error": f"An unexpected error occurred: {str(e)}"}

@app.post("/search_people")
async def search_people(payload: Dict = Body(...)):
    return {"success": True, "data": []}