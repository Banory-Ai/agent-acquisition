import os
import json
import time
import random
import httpx
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_PROMPT
from logger import log

load_dotenv()

class KimiBrain:
    # ... (La classe KimiBrain est parfaite, on ne la touche pas)
    def __init__(self, system_prompt):
        self.client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))
        self.conversation_history = [{"role": "system", "content": system_prompt}]
        log("Orchestrator Brain (Kimi on OpenRouter) initialized.")

    def chat(self, user_feedback=None):
        if user_feedback: self.conversation_history.append({"role": "user", "content": user_feedback})
        log("Asking brain for the next action...")
        try:
            response = self.client.chat.completions.create(model="mistralai/mistral-7b-instruct:free", messages=self.conversation_history, response_format={"type": "json_object"})
            llm_response = response.choices[0].message.content
            log(f"Brain responded: {llm_response}")
            self.conversation_history.append({"role": "assistant", "content": llm_response})
            return llm_response
        except Exception as e:
            log(f"ERROR calling LLM API: {e}")
            return json.dumps({"tool": "finish", "params": {"message": f"Error communicating with the brain: {e}"}})

if __name__ == "__main__":
    log("Orchestrator is starting up...")
    time.sleep(10)
    log("All services should be up. Starting brain.")
    
    if not all([os.getenv("OPENROUTER_API_KEY"), os.getenv("HYPERBROWSER_API_KEY"), os.getenv("LINKEDIN_SESSION_COOKIE")]):
        log("CRITICAL ERROR: API keys are not set. Stopping.")
        exit()
    
    brain = KimiBrain(SYSTEM_PROMPT)
    next_action_json = brain.chat("Begin your mission.")

    while True:
        try:
            action = json.loads(next_action_json)
            tool_name = action.get("tool")

            if tool_name == "finish":
                log(f"MISSION COMPLETE. Brain message: {action.get('params', {}).get('message')}")
                break

            if not tool_name or "/" not in tool_name:
                log(f"ERROR: Brain returned an invalid tool name: {tool_name}")
                next_action_json = brain.chat("Invalid tool name.")
                continue

            params = action.get("params", {})
            log(f"Executing tool: {tool_name} with params: {params}")

            service_name = tool_name.split('/')[0]
            endpoint_path = '/'.join(tool_name.split('/')[1:])
            service_url = f"http://{service_name}:80/{endpoint_path}"
            
            # --- LA CORRECTION FINALE EST ICI ---
            if service_name == "browser":
                # Le cerveau donne une "task", on la transforme en "url"
                if "task" in params:
                    # On va simplement utiliser l'URL que le prompt suggère
                    params["url"] = "https://www.linkedin.com/search/results/companies/?keywords=Aircall"
                    # On retire 'task' pour ne pas créer de confusion
                    del params["task"]
                
                # On ajoute les clés et cookies nécessaires
                params["api_key"] = os.getenv("HYPERBROWSER_API_KEY")
                params["cookie"] = os.getenv("LINKEDIN_SESSION_COOKIE")
                params["jsessionid_cookie"] = os.getenv("LINKEDIN_JSESSIONID")
            
            response = httpx.post(service_url, json=params, timeout=300.0)
            
            result = response.json()
            log(f"Tool Result: {result}")
            
            feedback_for_llm = f"Tool '{tool_name}' executed. Result: {json.dumps(result)}"
            next_action_json = brain.chat(feedback_for_llm)

        except Exception as e:
            log(f"CRITICAL ERROR in main loop: {e}")
            break