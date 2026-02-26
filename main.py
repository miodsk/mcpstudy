import asyncio
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp.client.stdio import stdio_client
from mcp import StdioServerParameters,ClientSession
from langchain_deepseek import ChatDeepSeek
from langchain.agents import create_agent

load_dotenv()
stdio_server_params = StdioServerParameters(
    command='python',
    args=['H:\pyProject\PythonProject\mcpstudy\servers\math_server.py']
)
llm = ChatDeepSeek(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    model='deepseek-chat'
)
async def main():
    async with stdio_client(stdio_server_params) as (read,write):
        async with ClientSession(read_stream=read,write_stream=write) as session:
            await session.initialize()
            print('Client session initialized')
            tools = await load_mcp_tools(session)
            print(tools)
            agent = create_agent(llm, tools=tools)
            res = await agent.ainvoke({'messages':[HumanMessage(content='2+2=什么？')]})
            print(res['messages'][-1].content)

if __name__  == "__main__":
    asyncio.run(main())
