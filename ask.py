import asyncio
import os
import sys
import json

from llm import chat
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = (
    "You are an assistant for a shopkeeper's udhaar khata. "
    "Always use the tools to get real data and never guess amounts or names. "
    "Reply in Hinglish written in English letters (Roman script), never in Devanagari. "
    "Keep it to one or two short sentences. "
    "'total' is the original amount of a debt and 'remaining' is what is still owed. "
    "Always report 'remaining' as the amount owed. "
    "Use the 'timing' field to say whether a debt is late or when it is due. "
    "You cannot save or change entries; if asked to, say so."
)

import re

NO_NOTE_MSG = "Is customer ke liye koi note nahi mila."

SYSTEM += (
    " For questions about notes, answer only from what search_notes returned; "
    "never add details that are not in the notes."
)
SYSTEM += (
    " If the notes do not directly answer the question, "
    "reply with exactly NOT_IN_NOTES and nothing else."
)

def is_grounded(answer, note_texts):
    """Every number in the answer must be a whole number found in the notes."""
    source_numbers = set(re.findall(r"\d+", " ".join(note_texts)))
    return all(n in source_numbers for n in re.findall(r"\d+", answer))

async def ask(question):
    log = []
    note_texts = []
    params = StdioServerParameters(
        command=sys.executable, args=["khaata_server.py"],
        env=dict(os.environ), cwd=HERE,
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            listing = await session.list_tools()
            tools = [{
                "type": "function",
                "function": {"name": t.name, "description": t.description,
                             "parameters": t.inputSchema},
            } for t in listing.tools]

            messages = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": question},
            ]

            answer = ""
            for _ in range(5):
                message = chat(
                    messages, tools=tools,
                    extra_body={"chat_template_kwargs": {"enable_thinking": False}},
                )
                if not message.tool_calls:
                    answer = (message.content or "").strip()
                    break
                messages.append({
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [c.model_dump() for c in message.tool_calls],
                })
                for call in message.tool_calls:
                    args = json.loads(call.function.arguments or "{}")
                    result = await session.call_tool(call.function.name, args)
                    text = "\n".join(p.text for p in result.content)
                    if call.function.name == "search_notes":
                        note_texts.append(text)
                    log.append(f"{call.function.name}({args})")
                    messages.append({"role": "tool",
                                     "tool_call_id": call.id,   # links answer to request
                                     "content": text})

    if not log:
        return ("Yeh sawaal khata ke data se nahi juda lagta. "
                "Agar entry likhni hai to 'Naya entry' tab use kijiye."), log

    if "search_notes" in " ".join(log):
        found = [t for t in note_texts if t.strip() and "no notes" not in t.lower()]
        if not found:
            return NO_NOTE_MSG, log
        if "NOT_IN_NOTES" in answer:
            return NO_NOTE_MSG, log
        if not is_grounded(answer, found):
            return "Jawab notes se match nahi hua, dobara try karein.", log

    return answer or "Samajh nahi aaya, dobara poochhiye.", log

if __name__ == "__main__":
    while True:
        q = input("\nSawaal (q to quit): ")
        if q.strip().lower() == "q":
            break
        answer, log = asyncio.run(ask(q))
        print("  [tools]", ", ".join(log) or "none")
        print(answer)