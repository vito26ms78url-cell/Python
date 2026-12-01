import asyncio
import os

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

DESTINATION = "https://gpt-file-bridge.workspace-897287.chatgpt.site/mcp"


async def main():
    token = os.getenv("BRIDGE_MCP_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    async with httpx.AsyncClient(
        headers=headers, timeout=20.0, follow_redirects=False
    ) as http:
        async with streamable_http_client(
            DESTINATION, http_client=http, terminate_on_close=False
        ) as (reader, writer, _):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                page = await session.list_tools()
                names = [
                    tool.name for tool in page.tools
                    if tool.name.replace("_", "").lower() == "bridgehealth"
                ]
                if len(names) != 1:
                    raise SystemExit("No unique bridgeHealth tool advertised.")

                result = await session.call_tool(names[0], arguments={})
                print(result.model_dump_json(by_alias=True, exclude_none=True))
                if result.isError:
                    raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())