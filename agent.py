import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent  # <--- Updated import
from langchain_core.prompts import ChatPromptTemplate
from tools import get_stock, update_stock, check_low_stock
# Load environment variables from the .env file
load_dotenv()

def get_inventory_agent():
    # 1. Initialize Gemini Pro (Excellent at reasoning and tool calling)
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.7-flash", 
        temperature=0
    )

    # 2. Define the tools the agent is allowed to use
    tools = [get_stock, update_stock, check_low_stock]

    # 3. Create the System Prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a highly capable inventory management assistant. 
        Your job is to help users query their warehouse database. 
        Always use the provided tools to check factual data before answering.
        If an item is not found, politely let the user know."""),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}") # This lets Gemini "think" and use tools
    ])

    # 4. Construct the tool-calling agent
    agent = create_tool_calling_agent(llm, tools, prompt)

    # 5. Create and return the Agent Executor
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    return agent_executor

# Quick test if you run this file directly
if __name__ == "__main__":
    print("🤖 Booting up the Gemini Pro Inventory Agent...")
    agent = get_inventory_agent()
    
    test_question = "Which items are running low on stock right now?"
    print(f"\nUser: {test_question}\n")
    
    response = agent.invoke({"input": test_question})
    print(f"\nFinal Answer: {response['output']}")