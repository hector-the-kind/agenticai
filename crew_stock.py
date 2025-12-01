import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from langchain_openai import ChatOpenAI
import yfinance as yf

# 1. SETUP LOCAL LLM
# This tells CrewAI to talk to your running LM Studio server
llm = ChatOpenAI(
    model="local-model", # Name doesn't matter for local
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# 2. DEFINE TOOLS
@tool("Stock Price Fetcher")
def get_stock_price(ticker: str):
    """
    Useful to get the stock price of a specific company.
    The input should be a ticker symbol (e.g. TATAMOTORS.NS, AAPL).
    """
    try:
        stock = yf.Ticker(ticker)
        price = stock.history(period="1d")['Close'].iloc[-1]
        return f"{price:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"


# 3. DEFINE AGENTS
researcher = Agent(
    role='Senior Stock Researcher',
    goal='Find the current stock price of Indian companies',
    backstory='You are an expert at finding financial data on the NSE and BSE. You are precise and only care about the numbers.',
    verbose=True, # This lets us see the agent "thinking" in the terminal
    memory=False,
    tools=[get_stock_price], # Give him the tool!
    llm=llm,
    allow_delegation=False
)

writer = Agent(
    role='Financial Analyst',
    goal='Write a one-sentence summary of the stock performance',
    backstory='You summarize financial data for busy investors. You are concise.',
    verbose=True,
    memory=False,
    llm=llm, # This agent doesn't need the tool, he just needs the Researcher's output
    allow_delegation=False
)

# 4. DEFINE TASKS
# Task 1: Get the data
task_research = Task(
    description='Find the current stock price of Tata Motors (TATAMOTORS.NS).',
    expected_output='The numerical value of the stock price.',
    agent=researcher
)

# Task 2: Write the report
task_analysis = Task(
    description='Write a brief summary stating the stock price found by the researcher.',
    expected_output='A clean sentence like: "Tata Motors is currently trading at X INR."',
    agent=writer,
    context=[task_research] # This creates the dependency! Writer waits for Researcher.
)

# 5. ASSEMBLE CREW
my_crew = Crew(
    agents=[researcher, writer],
    tasks=[task_research, task_analysis],
    process=Process.sequential # Run tasks in order (1 -> 2)
)

print("Crew is starting work...")
result = my_crew.kickoff()
print("\n########################\n")
print(result)