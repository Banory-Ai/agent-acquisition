from linkedin_api import Linkedin
from fastapi import FastAPI
app = FastAPI()
api = Linkedin("", "", authenticate=True)   # cookie lt+li_at fourni via .env
@app.get("/linkedin/search")
def search(keywords: str, geo: str = "fr"):
    res = api.search_people(keywords=keywords, regions=[geo])
    return res[:10]   # mini subset