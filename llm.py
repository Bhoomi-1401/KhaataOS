import tomllib
from pathlib import Path
from openai import OpenAI

SECRETS = Path(__file__).parent / ".streamlit" / "secrets.toml"
with open(SECRETS, "rb") as f:
    cfg = tomllib.load(f)

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1",
                api_key=cfg["NVIDIA_API_KEY"])
MODEL = cfg["LLM_MODEL"]

def chat(messages, **kwargs):
    reply = client.chat.completions.create(model=MODEL, messages=messages,
                                           temperature=0, **kwargs)
    return reply.choices[0].message
