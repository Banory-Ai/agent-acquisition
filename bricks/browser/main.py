from fastapi import FastAPI, HTTPException, Body
from typing import Dict
from hyperbrowser import AsyncHyperbrowser, models

app = FastAPI()

@app.post("/fetch_html")
async def fetch_html_with_hyperbrowser(payload: Dict = Body(...)):
    url = payload.get("url")
    api_key = payload.get("api_key")
    li_at_cookie = payload.get("li_at_cookie")
    jsessionid_cookie = payload.get("jsessionid_cookie")

    if not url or not api_key:
        raise HTTPException(status_code=400, detail="Missing 'url' or 'api_key'")

    try:
        client = AsyncHyperbrowser(api_key=api_key)

        cookies_to_set = []
        if li_at_cookie:
            cookies_to_set.append({"name": "li_at", "value": li_at_cookie, "domain": ".linkedin.com"})
        if jsessionid_cookie:
            cookies_to_set.append({"name": "JSESSIONID", "value": f'"{jsessionid_cookie}"', "domain": ".linkedin.com"})

        # --- LA CORRECTION FINALE EST ICI ---
        # On passe les cookies et les options de session au bon endroit
        scrape_params = models.StartScrapeJobParams(
            url=url,
            scrape_options={"formats": ["html"]},
            session_options={
                "use_proxy": False, # Reste sur le forfait gratuit
                "cookies": cookies_to_set if cookies_to_set else None
            }
        )
        
        scrape_result = await client.scrape.start_and_wait(params=scrape_params)

        if scrape_result.status == "completed":
            html_content = scrape_result.data.html
            if html_content:
                if "Sign in" in html_content or "checkpoint" in html_content:
                    return {"success": False, "error": "Redirected to login/checkpoint page."}
                return {"success": True, "html": html_content}
            else:
                return {"success": False, "error": "No HTML returned."}
        else:
            return {"success": False, "error": f"Scrape job failed: {scrape_result.status}", "details": scrape_result.data}

    except Exception as e:
        return {"success": False, "error": f"Hyperbrowser SDK Error: {str(e)}"}