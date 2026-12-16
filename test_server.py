import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = os.path.dirname(os.path.abspath(__file__))


async def main():
    params = StdioServerParameters(
        command=sys.executable,           # the same python that runs this file
        args=["khaata_server.py"],
        env=dict(os.environ),             # pass the full environment to the server
        cwd=HERE,                         # start the server inside the KhaataOS folder
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            listing = await session.list_tools()
            print("TOOLS THE MODEL WILL SEE:")
            for t in listing.tools:
                print(f"- {t.name}: {t.description}\n")

            calls = [
                ("get_balance", {"name": "Golu"}),
                ("get_balance", {"name": "Nobody"}),
                ("list_late_customers", {}),
            ]
            for name, args in calls:
                result = await session.call_tool(name, args)
                print(name, args, "->")
                for part in result.content:
                    print("  ", part.text)


asyncio.run(main())