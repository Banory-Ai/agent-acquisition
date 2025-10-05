import os, json, time, httpx
from kimik import Kimi  # pip install kimik
from bricks import fetch_light, logger
k = Kimi(api_key=os.getenv("KIMI_KEY"))
prompt = open("prompts.py").read()

while True:
    resp = k.chat(prompt, temperature=0.3)
    tool_call = json.loads(resp)
    brick = tool_call["tool"]
    params = tool_call["params"]
    # appel local
    r = httpx.post(f"http://{brick}:80/{brick}", json=params).json()
    # renvoie résultat à Kimi
    k.feedback(tool_call["id"], r)
    # fin ?
    if tool_call.get("final"):
        break
    time.sleep(random.uniform(5,15))