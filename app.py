import streamlit as st
from agent import get_inventory_agent, pre_llm_firewall, create_db_snapshot
from tools import log_agent_decision

# 1. Set up the visual page configuration
st.set_page_config(page_title="Warehouse AI Agent", page_icon="📦")
st.title("📦 Warehouse Inventory AI")
st.markdown("Chat with your local SQLite database using Gemini Pro!")

# 2. Initialize the agent and chat history in the session state
# This prevents the app from forgetting the conversation every time you type
if "agent" not in st.session_state:
    st.session_state.agent = get_inventory_agent()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your warehouse AI. Ask me about stock levels or tell me to update inventory!"}
    ]

# 3. Display all previous chat messages on the screen
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Create the chat input box for the user
if prompt := st.chat_input("Ask about inventory (e.g., 'Check low stock')..."):
    
    # Show what the user typed on the screen
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Show a loading spinner while the agent thinks
    with st.chat_message("assistant"):
        with st.spinner("Analyzing input..."):
            
            # --- SECURITY LAYER 1: The Pre-LLM Firewall ---
            is_safe, reason = pre_llm_firewall(prompt)
            
            if not is_safe:
                # If the firewall catches it, block it immediately and stop
                st.error(f"🚨 SECURITY ALERT: {reason}")
                log_agent_decision("Unknown (Blocked)", prompt, "Reject", reason)
                st.session_state.messages.append({"role": "assistant", "content": f"Blocked: {reason}"})
                st.stop()  # Stops execution so it doesn't hang or hit Gemini
            
            # --- SECURITY LAYER 2: Pre-Feed Snapshot for Rollback ---
            create_db_snapshot()

            try:
                # Pass the input to Gemini
                response = st.session_state.agent.invoke({"input": prompt})
                answer = response["output"]
                
                # If Google returns a raw list of data blocks, just extract the text
                if isinstance(answer, list):
                    answer = answer[0]["text"]
                
                # Display the answer and save it to history
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"An error occurred: {e}")