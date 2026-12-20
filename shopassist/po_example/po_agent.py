"""HOST: Claude decides which tool to call, on any of the MCP servers
listed in mcp.json. This program only reads the config, connects, and
passes calls and results along.

  python po_agent.py
  python po_agent.py "Which of my parts are below reorder level?"

Flow:  question -> Claude picks a tool -> this program sends it to the
right MCP server -> result goes back to Claude -> repeat -> final answer.
"""
import asyncio
import json
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv(override=True)
client = Anthropic()

MODEL = "claude-sonnet-5-5"
SYSTEM = (
    "You are the assistant of a vendor that supplies parts to an OEM. "
    "Use the tools to read and acknowledge the vendor's purchase orders "
    "and to check the OEM's stock of the vendor's parts. Answer briefly."
)

# Who is logged in. In a real system this comes from authentication.
# The host adds it to every call; the model never sees or chooses it.
VENDOR_ID = "V-ACME"

CONFIG = Path(__file__).parent / "mcp.json"


def server_params(entry):
    """One entry of mcp.json -> how to start that server."""
    command = sys.executable if entry["command"] == "python" else entry["command"]
    args = [str(CONFIG.parent / a) if a.endswith(".py") else a
            for a in entry.get("args", [])]
    return StdioServerParameters(command=command, args=args)


def to_claude_tool(server_name, tool):
    """MCP tool -> Claude tool definition. The name gets the server name as
    a prefix (po__..., inventory__...) so two servers cannot clash, and
    vendor_id is hidden from the model."""
    schema = json.loads(json.dumps(tool.input_schema))
    schema.get("properties", {}).pop("vendor_id", None)
    schema["required"] = [r for r in schema.get("required", [])
                          if r != "vendor_id"]
    return {"name": f"{server_name}__{tool.name}",
            "description": tool.description, "input_schema": schema}


async def main(question):
    entries = json.loads(CONFIG.read_text())["mcpServers"]
    async with AsyncExitStack() as stack:
        sessions = {}   # server name -> connected session
        tools = []      # all tools of all servers, for Claude
        for name, entry in entries.items():
            read, write = await stack.enter_async_context(
                stdio_client(server_params(entry)))
            session = await stack.enter_async_context(
                ClientSession(read, write))
            await session.initialize()
            sessions[name] = session
            listed = (await session.list_tools()).tools
            tools += [to_claude_tool(name, t) for t in listed]
            print(f"[HOST] connected to '{name}': {[t.name for t in listed]}")
        print(f"[HOST] logged in as {VENDOR_ID}\n")
        print(f"User: {question}\n")

        messages = [{"role": "user", "content": question}]
        turn = 0
        while True:
            turn += 1
            response = client.messages.create(
                model=MODEL,
                max_tokens=1000,
                output_config={"effort": "low"},
                system=SYSTEM,
                tools=tools,
                messages=messages,
            )
            print(f"[turn {turn}] stop_reason = {response.stop_reason}")
            if response.stop_reason != "tool_use":
                break
            messages.append({"role": "assistant",
                             "content": response.content})
            results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                server_name, tool_name = block.name.split("__", 1)
                args = {**block.input, "vendor_id": VENDOR_ID}
                print(f"[CLAUDE] wants: {block.name}({block.input})")
                result = await sessions[server_name].call_tool(tool_name, args)
                text = result.content[0].text
                print(f"[{server_name.upper()}] reply: "
                      f"{' '.join(text.split())[:110]}...\n")
                results.append({"type": "tool_result",
                                "tool_use_id": block.id,
                                "content": text})
            messages.append({"role": "user", "content": results})

        for block in response.content:
            if block.type == "text":
                print(f"\nAssistant: {block.text}")


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or (
        "Which of my purchase orders are open, and are any of the parts "
        "in them below the OEM's reorder level?")
    asyncio.run(main(question))
