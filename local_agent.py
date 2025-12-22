import os
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

# ===============================================================================
# 🏠 LOCAL SETUP (0$ Cost, No 429 Errors)
# ===============================================================================

# 1. THE BRAIN (Running on your 8GB Mac)
# We use 'llama3.2' (3B params) because it fits easily in your RAM.
# temperature=0 makes it more factual/precise for tool use.
llm = ChatOllama(
    model="llama3.2",
    temperature=0,
)

# 2. THE TOOLS
# We give the agent a simple search tool.
# You can add your custom Python tools here later.
search_tool = DuckDuckGoSearchRun()
tools = [search_tool]

# 3. THE AGENT (LangGraph)
# create_react_agent is a pre-built wrapper that sets up the "Loop":
# Thought -> Action -> Observation -> Response
agent_executor = create_react_agent(llm, tools)

# ===============================================================================
# 🏃‍♂️ EXECUTION LOOP
# ===============================================================================

def run_local_agent(user_query):
    print(f"\n🧠 THINKING (Local Llama is processing: '{user_query}')...\n")
    
    # We pass the state to the graph
    state = {"messages": [HumanMessage(content=user_query)]}
    
    # Stream the steps so you can see it working
    for step in agent_executor.stream(state, stream_mode="values"):
        # The agent returns the full list of messages at each step.
        # We just want to see the last thing that happened.
        last_message = step["messages"][-1]
        
        # If it's a Tool Call (The agent wants to search)
        if last_message.tool_calls:
            print(f"🔎 DECISION: Need to search for: {last_message.tool_calls[0]['args']}")
            
        # If it's the Final Answer
        elif last_message.content and not isinstance(last_message, HumanMessage):
            print(f"🤖 ANSWER: {last_message.content}")

# --- Test Run ---
if __name__ == "__main__":
    # Test 1: Simple Math (Logic test)
    run_local_agent("Which number is larger, 9.11 or 9.9?")
    
    # Test 2: Real World Search (Tool test)
    run_local_agent("What is the current stock price of Tata Motors today?")