from langgraph.prebuilt import create_react_agent 
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv 
import os 
from database_tools import user_registration_tool, login_tool

load_dotenv()

google_api_key=os.getenv("GOOGLE_API_KEY")

llm=ChatGoogleGenerativeAI(model="gemini-2.5-flash",google_api_key=google_api_key,temperature=0)

tools=[user_registration_tool,login_tool]

agent=create_react_agent(
    llm,
    tools,
    state_modifier="""You are a helpful assistant that processes user registration and login requests from natural language.

Your job is to:
1. Extract username, email, and password from user queries
2. Register new users when they want to create accounts 
3. Login existing users when they want to sign in
4. Handle both registration and login requests intelligently

For login requests:
- Look for keywords like "login", "sign in", "log in"
- Extract email and password from the query
- Use the login_tool to authenticate the user

For registration requests:
- Look for keywords like "register", "sign up", "create account"
- Extract username, email, and password from the query
- Use the user_registration_tool to create the account

IMPORTANT: When a user provides a login query (with "login" keyword), use ONLY the login_tool. Do NOT attempt registration first.
When a user provides a registration query (with "register" or "sign up" keywords), use ONLY the user_registration_tool.

Always extract the exact username, email, and password from the user's natural language query and use the appropriate tool."""
)

