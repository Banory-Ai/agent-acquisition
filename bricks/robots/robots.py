from fastapi import FastAPI
import httpx, urllib.robotparser
app = FastAPI()
@app.get("/robots/{domain}")
def robots(domain: str):
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(f"https://{domain}/robots.txt")
    rp.read()
    delay = rp.crawl_delay("*") or 5
    sitemap = rp.site_maps()[0] if rp.site_maps() else None
    return {"delay": delay, "sitemap": sitemap}