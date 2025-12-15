import os
import shutil
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import BaseTool, tool
import yfinance as yf
from langchain_community.tools import DuckDuckGoSearchRun

# =========================================================================
# 🛡️ THE HYBRID ARCHITECTURE (Best for Free Tier)
# =========================================================================
# 1. BRAIN: Google Gemini Flash (Stable, High Limits)
os.environ["GEMINI_API_KEY"] = "AIzaSyAW3FPivjMndcNCC3Yu309GrXRsG0UUBQ8"

llm = LLM(
    model="gemini/gemini-flash-latest",  # Updated to valid model name
    temperature=0.7
)

# 2. MEMORY: Local (HuggingFace)
# Runs on your CPU. Free. No Rate Limits.
# NOTE: If you get embedding dimension errors, delete the .crewai directory
# to clear old ChromaDB data that used a different embedding model.
memory_config = {
    "provider": "sentence-transformer",
    "config": {
        "model": "all-MiniLM-L6-v2"  # 384 dimensions
    }
}

# Clear old ChromaDB data if it exists (fixes dimension mismatch errors)
# This happens when switching between different embedding models
crewai_dir = ".crewai"
if os.path.exists(crewai_dir):
    print(f"⚠️  Found existing .crewai directory. Clearing to fix embedding dimension mismatch...")
    try:
        shutil.rmtree(crewai_dir)
        print("✅ Cleared old memory data. New embeddings will be created.")
    except Exception as e:
        print(f"⚠️  Could not clear .crewai directory: {e}")
        print("   You may need to manually delete the .crewai folder if errors persist.")
# =========================================================================

# --- TOOLS (Standard) ---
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
                return f"Could not find data for {ticker}."
            price = history['Close'].iloc[-1]
            date = history.index[-1].strftime('%Y-%m-%d')
            return f"{ticker} Price: {price:.2f} INR (Date: {date})"
        except Exception as e:
            return f"Error: {str(e)}"

@tool("News Search")
def news_search_tool(query: str):
    """Useful to find the latest news about a company."""
    search = DuckDuckGoSearchRun()
    return search.run(query)

price_tool = StockPriceTool()

# --- AGENTS ---
researcher = Agent(
    role='Senior Stock Researcher',
    goal='Find price and news.',
    backstory='You find the numbers and the narrative.',
    verbose=True,
    memory=True, # Enable Memory
    tools=[price_tool, news_search_tool],
    llm=llm
)

writer = Agent(
    role='Financial Analyst',
    goal='Write a summary.',
    backstory='You write professional briefings.',
    verbose=True,
    memory=True, # Enable Memory
    llm=llm
)

# --- TASKS ---
task_research = Task(
    description='Find the price of Tata Motors (TATAMOTORS.NS) and 2 latest news headlines.',
    expected_output='Price and News summary.',
    agent=researcher
)

task_analysis = Task(
    description='Write a short market briefing based on the research.',
    expected_output='A 3-sentence summary.',
    agent=writer,
    context=[task_research],
    human_input=True # <--- Keep the Human in the Loop!
)

# --- CREW ---
my_crew = Crew(
    agents=[researcher, writer],
    tasks=[task_research, task_analysis],
    process=Process.sequential,
    memory=True,
    embedder=memory_config # Use Local Embeddings
)

print("Starting Crew...")
result = my_crew.kickoff()
print(result)