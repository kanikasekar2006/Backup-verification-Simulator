from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("XAI_API_KEY")
if not api_key:
    raise SystemExit("XAI_API_KEY is not configured.")

client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")

try:
    models = client.models.list()
    for model in models:
        print(getattr(model, "id", getattr(model, "name", str(model))))
except Exception as exc:
    print(f"[Grok model check error]: {exc}")