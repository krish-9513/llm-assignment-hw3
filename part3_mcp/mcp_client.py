import asyncio, os, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

server_params = StdioServerParameters(command=sys.executable, args=["weather_server.py"])

PROMPT = ("What's the current weather in Bloomington, Indiana? "
          "Also give me a 3-day forecast and convert today's temperature to Fahrenheit.")

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools exposed by server:", [t.name for t in tools.tools])

            response = await client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=PROMPT,
                config=types.GenerateContentConfig(tools=[session], temperature=0),
            )
            for turn in (response.automatic_function_calling_history or []):
                for part in turn.parts:
                    if part.function_call:
                        print("TOOL CALL:", part.function_call.name, dict(part.function_call.args))
            print("\nFINAL ANSWER:\n", response.text)

asyncio.run(main())