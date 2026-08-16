from agent import get_inventory_agent

def main():
    print("="*50)
    print("📦 Welcome to the Warehouse AI Assistant!")
    print("Type 'exit' or 'quit' to end the conversation.")
    print("="*50)
    
    # Initialize the agent from your agent.py file
    agent_executor = get_inventory_agent()
    
    while True:
        # 1. Get user input
        user_input = input("\nYou: ")
        
        # 2. Check if the user wants to leave
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("🤖 Agent: Goodbye! Have a great day.")
            break
            
        # Ignore empty messages
        if not user_input.strip():
            continue
            
        # 3. Send the input to the Gemini agent
        try:
            print("🤖 Agent is thinking...")
            response = agent_executor.invoke({"input": user_input})
            print(f"\n🤖 Agent: {response['output']}")
        except Exception as e:
            print(f"\n⚠️ An error occurred: {e}")

if __name__ == "__main__":
    main()