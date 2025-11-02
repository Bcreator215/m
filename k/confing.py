import json

with open("confing.json", "r", encoding="utf-8") as f:
    data = json.load(f)

TOKEN = data["TOKEN"]
ADMIN_ID = data["ADMIN_ID"]
FORCE_CHANNEL = data["FORCE_CHANNEL"]
ADMIN_LINK = data["ADMIN_LINK"]
