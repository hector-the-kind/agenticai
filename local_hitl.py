import os
# 1. ENABLE DEBUGGING (The "Logs")
from langchain_core.globals import set_debug
set_debug(True) # <--- This prints every input/output to the terminal
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

# 1. SETUP: The Brain & Tools
# ---------------------------------------------------------
print("🧠 Loading Llama 3.2 (Local)...")
llm = ChatOllama(model="llama3.2", temperature=0)
tools = [DuckDuckGoSearchRun()]

# 2. MEMORY (The Checkpointer)
# ---------------------------------------------------------
# In LangGraph, to "pause" and "resume", we MUST save the state.
# MemorySaver keeps the conversation in your RAM.
memory = MemorySaver()

# 3. THE AGENT (With the Pause Button)
# ---------------------------------------------------------
# interrupt_before=["tools"] -> "Stop exactly before you run any tool"
agent_graph = create_agent(
    llm,
    tools,
    checkpointer=memory,
    interrupt_before=["tools"],
)

# 4. THE EXECUTION LOGIC
# ---------------------------------------------------------
def run_interactive_session(user_query):
    # A unique thread ID so the memory knows which conversation this is
    config = {"configurable": {"thread_id": "1"}}
    
    print(f"\n👤 USER: {user_query}")
    
    # START THE AGENT
    # It will run until it hits the "interrupt" (before the tool)
    for event in agent_graph.stream(
        {"messages": [HumanMessage(content=user_query)]}, 
        config, 
        stream_mode="values"
    ):
        last_msg = event["messages"][-1]
        if last_msg.content:
            print(f"🤖 AGENT: {last_msg.content}")

    # CHECK STATE
    # The agent has paused. Let's look at what it wants to do.
    snapshot = agent_graph.get_state(config)
    
    if snapshot.next:
        # If the next step is a tool call...
        print("\n🛑 INTERRUPT: The Agent wants to use a Tool.")
        # We can peek at the pending action (advanced), but for now we just ask.
        
        user_approval = input("👉 Approve this action? (y/n): ")
        
        if user_approval.lower() == "y":
            print("✅ APPROVED. Resuming...")
            # RESUME THE AGENT
            # We pass 'None' to say "Just keep going where you left off"
            for event in agent_graph.stream(None, config, stream_mode="values"):
                last_msg = event["messages"][-1]
                # Print the tool output or final answer
                if "tool_output" in str(event): 
                    print("🔧 TOOL RAN.")
                if last_msg.content:
                     print(f"🤖 AGENT: {last_msg.content}")
        else:
            print("❌ DENIED. Ending session.")

if __name__ == "__main__":
    run_interactive_session("Find the current stock price of Apple (AAPL).")