import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent 
from langchain_core.prompts import ChatPromptTemplate
from tools import get_stock, update_stock, check_low_stock
import re
import shutil

# Load environment variables from the .env file
load_dotenv()

def create_db_snapshot():
    """Creates a point-in-time backup of the database before untrusted operations."""
    if os.path.exists('inventory.db'):
        shutil.copy('inventory.db', 'inventory_backup.db')
        print("Pre-feed snapshot created for rollback safety.")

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
        ("placeholder", "{agent_scratchpad}") 
    ])

    # 4. Construct the tool-calling agent
    agent = create_tool_calling_agent(llm, tools, prompt)

    # 5. Create and return the Agent Executor
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    return agent_executor

def pre_llm_firewall(feed_text):
    # Convert to lowercase for easy matching
    text_lower = feed_text.lower()
    
    # 1. Block Prompt Injections
    injection_phrases = ["ignore previous", "system prompt", "disregard", "forget all"]
    if any(phrase in text_lower for phrase in injection_phrases):
        return False, "Reject: LLM Prompt Injection detected."
        
    # 2. Block Shell/SQL Commands
    if re.search(r"(rm -rf|drop table|select \* from|insert into)", text_lower):
        return False, "Reject: Executable command pattern detected."
        
    # 3. Block CSV Formula Injection
    if feed_text.strip().startswith(("=", "+", "-", "@")):
        return False, "Reject: Potential CSV Formula Injection detected."
        
    return True, "Safe"

# Quick test if you run this file directly
if __name__ == "__main__":
    print("🤖 Booting up the Gemini Pro Inventory Agent...")
    agent = get_inventory_agent()
    
    test_question = "Which items are running low on stock right now?"
    print(f"\nUser: {test_question}\n")
    
    response = agent.invoke({"input": test_question})
    print(f"\nFinal Answer: {response['output']}")
    
