from config import get_secret
from openai import OpenAI

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1",
                api_key=get_secret("NVIDIA_API_KEY"))
MODEL = get_secret("LLM_MODEL")

def chat(messages, **kwargs):
    reply = client.chat.completions.create(model=MODEL, messages=messages,
                                           temperature=0, **kwargs)
    return reply.choices[0].message
