from fastapi import FastAPI
import urllib.robotparser
import httpx

app = FastAPI()

@app.get("/robots/{domain}")
def get_robots_info(domain: str):
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(f"https://{domain}/robots.txt")
    try:
        rp.read()
        delay = rp.crawl_delay("*") or 10
        sitemaps = rp.site_maps() or []
        return {"delay": delay, "sitemaps": sitemaps}
    except Exception:
        return {"delay": 10, "sitemaps": []}