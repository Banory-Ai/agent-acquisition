FROM python:3.11-slim

# On garde git au cas où une sous-dépendance en aurait besoin.
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache -r requirements.txt

COPY . .
CMD ["python", "main.py"]