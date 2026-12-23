import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

load_dotenv()


async def main() -> None:
    """Connect to math and weather MCP servers and run a query with the agent."""
    math_server_path = str(Path(__file__).with_name("mathserver.py"))
    client = MultiServerMCPClient(
        {
            "math": {
                "command": sys.executable,
                "args": [math_server_path],
                "transport": "stdio",
            },
            "weather": {
                "url": "http://127.0.0.1:8000/mcp",
                "transport": "streamable_http",
            },
        }
    )

    tools = await client.get_tools()
    model = ChatGroq(model="openai/gpt-oss-20b")
    agent = create_react_agent(model, tools)

    math_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "What is (3+5)*12 ?"}]}
    )

    print("Maths response:", math_response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())