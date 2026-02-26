from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
import os
import asyncio

from mcp import StdioServerParameters

load_dotenv()
llm = ChatDeepSeek(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    model='deepseek-chat'
)
async def main():
    print("Hello, world!")


if __name__ == "__main__":
    asyncio.run(main())