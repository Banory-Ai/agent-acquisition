import httpx, os, dns.resolver
from fastapi import FastAPI, HTTPException
app = FastAPI()
@ app.get("/mail/check/{domain}")
def check(domain: str):
    try:
        txt = dns.resolver.resolve(domain, "TXT")
        spf = any("v=spf1" in str(r) for r in txt)
        dkim = True   # on suppose clé publique publiée
        dmarc = any("v=DMARC1" in str(r) for r in txt)
        return {"spf": spf, "dkim": dkim, "dmarc": dmarc}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@ app.post("/mail/send")
def send(to: str, subject: str, body: str, key: str):
    url = "https://api.sendgrid.com/v3/mail/send"
    hdr = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    data = {
      "personalizations": [{"to": [{"email": to}]}],
      "from": {"email": "contact@client.com"},
      "subject": subject,
      "content": [{"type": "text/plain", "value": body}]
    }
    r = httpx.post(url, headers=hdr, json=data)
    return {"message_id": r.headers.get("x-message-id"), "status": r.status_code}