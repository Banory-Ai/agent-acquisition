# orchestrator/logger.py

import os
from datetime import datetime

def log(message: str):
    """Affiche un message de log dans la console avec un timestamp."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"{timestamp} - {message}", flush=True) # flush=True force l'écriture immédiate

def write_lead(data: dict):
    """Simule l'écriture d'un lead et l'affiche dans la console."""
    log(f"SUCCESS: Lead for {data.get('company')} would be saved here.")
    print(data)