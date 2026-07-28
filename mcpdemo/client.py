from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
import asyncio 
import os 

from dotenv import load_dotenv
load_dotenv()

async def main():
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["mathserver.py"], # Ensure correct absolute path
                "transport": "stdio"
            },
            "weather": {
                "url": "http://127.0.0.1:8000/mcp",
                "transport": "streamable_http"
            }
        }
    )

    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
    tools = await client.get_tools() 
    model = ChatGroq(model="qwen/qwen3-32b")
    agent = create_react_agent(
        model, 
        tools=tools
    )
    math_response = await agent.ainvoke({"messages": [{"role": "user", "content": "What is 2 + 5 and then multipled by 10?"}]})
    print("Math Response:", math_response["messages"][-1].content)
    
    weather_response = await agent.ainvoke({"messages": [{"role": "user", "content": "What is the weather in London?"}]})
    print("Weather Response:", weather_response["messages"][-1].content)

asyncio.run(main())
