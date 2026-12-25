import asyncio
import json
import os
import sys

from mcp import Client

SERVER = "https://api.botproxy.net/mcp?key=" + os.environ["BOTPROXY_API_KEY"]


async def read_page(client, url, phrase):
    page = await client.call_tool("fetch_url", {"url": url})
    text = page.content[0].text
    if not page.is_error and phrase in text:
        return text

    answer = await client.call_tool("diagnose_url", {"url": url, "phrase": phrase})
    if answer.is_error:
        return "Could not check the page: " + answer.content[0].text
    report = json.loads(answer.content[0].text)
    print("Verdict:", report["verdict"])

    call = report["next_call"]
    if call is None or call["tool"] != "fetch_url":
        return report["explanation"]
    page = await client.call_tool(call["tool"], call["arguments"])
    return page.content[0].text


async def main(url, phrase):
    async with Client(SERVER) as client:
        print((await read_page(client, url, phrase))[:300])


asyncio.run(main(*sys.argv[1:3]))
