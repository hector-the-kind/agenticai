import os
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import BaseTool, tool
import yfinance as yf
from langchain_community.tools import DuckDuckGoSearchRun

# ==============================================================================
# 🔄 CONFIGURATION SWITCH: FROM GEMINI TO GROQ
# ==============================================================================
# REASON: Google Gemini Free Tier hits "429 Quota" errors when Memory is enabled.
# SOLUTION: Use Groq for the LLM (High rate limits) + Local HuggingFace for Memory (0 API calls).
# DEPENDENCIES: pip install langchain-groq sentence-transformers
# ==============================================================================

# 1. API KEY SETUP
# os.environ["GEMINI_API_KEY"] = "..." # <--- Disabled to prevent quota errors
MY_GROQ_API_KEY = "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"
os.environ["GROQ_API_KEY"] = MY_GROQ_API_KEY

# 2. THE BRAIN (LLM)
# Updated to Llama 3.1 (the new standard)
llm = LLM(
    model="groq/llama-3.1-8b-instant",
    temperature=0.7
)
# 3. THE MEMORY (EMBEDDER)
# We use 'sentence-transformer' (singular) to run locally.
# This tells CrewAI to use the python library, not the web API.
memory_config = {
    "provider": "sentence-transformer", # <--- CHANGED THIS LINE
    "config": {
        "model": "all-MiniLM-L6-v2"
    }
}

# 2. DEFINE TOOLS

# Tool A: The Market Data (Your robust version)
class StockPriceTool(BaseTool):
    name: str = "Stock Price Fetcher"
    description: str = "Useful to get the stock price. Input: Ticker symbol (e.g. TATAMOTORS.NS)."

    def _run(self, ticker: str) -> str:
        try:
            ticker = ticker.strip("'").strip('"').upper()
            if not ticker.endswith(".NS") and not ticker.endswith(".BO") and not ticker.isalpha():
                ticker += ".NS"
            
            stock = yf.Ticker(ticker)
            history = stock.history(period="1mo")
            
            if history.empty:
                if ticker.endswith(".NS"):
                    return self._run(ticker.replace(".NS", ".BO"))
                return f"Could not find data for {ticker}."
            
            price = history['Close'].iloc[-1]
            last_date = history.index[-1].strftime('%Y-%m-%d')
            return f"{ticker} price: {price:.2f} INR (Date: {last_date})"
        except Exception as e:
            return f"Error: {str(e)}"

# Tool B: The News Search (New!)
@tool("News Search")
def news_search_tool(query: str):
    """Useful to find the latest news about a company. Input: A search query."""
    search = DuckDuckGoSearchRun()
    return search.run(query)

# Instantiate tools
price_tool = StockPriceTool()
# news_tool is already instantiated by the @tool decorator

# 3. DEFINE AGENTS
# The Researcher now has TWO tools: Price AND News
researcher = Agent(
    role='Senior Stock Researcher',
    goal='Find the current stock price and LATEST news reasons for the movement.',
    backstory='You are a market expert. You find the number first, then search for news to explain why it moved.',
    verbose=True,
    memory=False,
    tools=[price_tool, news_search_tool], # <--- POWER UP!
    llm=llm,
    allow_delegation=False
)

writer = Agent(
    role='Financial Analyst',
    goal='Write a paragraph analyzing the stock.',
    backstory='You write for investors. Combine the price data with the news to give a "Buy/Sell" vibe.',
    verbose=True,
    memory=False,
    llm=llm,
    allow_delegation=False
)

# 4. DEFINE TASKS
# We make the task slightly more complex
task_research = Task(
    description='1. Find the stock price of Tata Motors (TATAMOTORS.NS). \n2. Find the top 2 latest news headlines about Tata Motors. \n3. Return both.',
    expected_output='Price data and News summary.',
    agent=researcher
)

task_analysis = Task(
    description='Write a market update. Start with the price, then explain the news context.',
    expected_output='A 3-sentence market briefing.',
    agent=writer,
    context=[task_research],
    human_input=True # <--- THE MAGIC SWITCH
)
# 5. ASSEMBLE CREW
my_crew = Crew(
    agents=[researcher, writer],
    tasks=[task_research, task_analysis],
    process=Process.sequential,
    memory=True, # <--- Turn on the brain
    embedder=memory_config # <--- Uses local CPU, no API calls
)

print("Crew is starting work...")
result = my_crew.kickoff()
print("\n########################\n")
print(result)
