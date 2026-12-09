import requests
import json

BASE_URL = "https://statsapi.mlb.com/api/v1"
TEAM_ID = 119

url = f"{BASE_URL}/teams/{TEAM_ID}"

response = requests.get(url, timeout=30)
response.raise_for_status()

data = response.json()

print(json.dumps(data, indent=4))