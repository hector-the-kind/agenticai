import json
# 1. ENABLE DEBUGGING (The "Logs")
from langchain_core.globals import set_debug
set_debug(True) 
import sqlite3
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver # <--- The new Disk Saver

# 1. SETUP
llm = ChatOllama(model="llama3.2", temperature=0)
tools = [DuckDuckGoSearchRun()]

# 2. PERSISTENCE (The Disk Database)
# We create a connection to a local file named 'memory.sqlite'
# check_same_thread=False is needed for some environments, good practice here.
conn = sqlite3.connect("memory.sqlite", check_same_thread=False)
memory = SqliteSaver(conn)

# 3. THE AGENT
agent_graph = create_agent(llm, tools, checkpointer=memory)

# 4. RUN LOOP
def chat_with_memory(user_query):
    # This ID acts like a "User Login". 
    # As long as you use "thread_1", the agent remembers YOU.
    config = {"configurable": {"thread_id": "thread_1"}}
    
    print(f"\n👤 USER: {user_query}")
    
    # We use the existing graph state
    for event in agent_graph.stream(
        {"messages": [HumanMessage(content=user_query)]}, 
        config, 
        stream_mode="values"
    ):
        last_msg = event["messages"][-1]
        if last_msg.content and not isinstance(last_msg, HumanMessage):
             print(f"🤖 AGENT: {last_msg.content}")

if __name__ == "__main__":
    # We will simulate a conversation that spans time.
    
    print("--- SESSION 1 ---")
    chat_with_memory("Hi, my name is Saumitra. I am learning AI.")
    
    print("\n--- SESSION 2 (Simulating a restart) ---")
    chat_with_memory("What is my name?")