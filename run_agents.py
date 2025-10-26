from database_agents import agent
import asyncio

async def test_agent():
    """Test function to verify agent functionality"""
    response = await agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": "Register a new user with username TestUser, email test@example.com and password Test123!"
        }]
    })
    print(response["messages"][-1].content)

if __name__ == "__main__":
    asyncio.run(test_agent())

