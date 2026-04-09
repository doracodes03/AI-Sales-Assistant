import requests
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

res = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}")
data = res.json()
print("Available generateContent models:")
for model in data.get('models', []):
    methods = model.get('supportedGenerationMethods', [])
    if "generateContent" in methods:
        print(model['name'].replace('models/', ''))
