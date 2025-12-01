Here is a unified `README.md` that documents your journey from a raw Python loop to a sophisticated Multi-Agent Crew.

You can save this file in the root of your project folder.

-----

````markdown
# 🚀 Zero to Agentic AI: A 2-Week Journey

This repository documents a progressive learning path into **Agentic AI**. It contains the code and logic for building AI agents that can reason, use tools, and collaborate—starting from raw Python logic and evolving into an industry-standard multi-agent framework.

## 📚 Project Overview

| Module | Focus | Architecture | Key Technologies |
| :--- | :--- | :--- | :--- |
| **Week 1** | **The Raw Loop** | Single-Agent Router (Brain-Hand-Nervous System) | Python, `json`, `yfinance`, Local LLM (Llama 3) |
| **Week 2** | **The Crew** | Multi-Agent Orchestration (Researcher + Analyst) | **CrewAI**, Google Gemini 2.0, `duckduckgo-search` |

---

## 🏗️ Week 1: The "Hello World" of Agents
**Goal:** Demystify Agentic AI by building a "Router Agent" from scratch without frameworks.

### How It Works
We implemented a manual **ReAct Loop** (Reason -> Act) where the LLM outputs JSON decisions.
1.  **The Nervous System:** A Python script listens to the user and parses JSON responses.
2.  **The Router:** If the LLM asks for `"tool": "calculator"`, the script runs `eval()`. If it asks for `"tool": "stock_price"`, it runs `yfinance`.
3.  **The Brain:** Originally powered by a local Llama 3.2 model (via LM Studio).

### Key Files
* `agent.py` - The complete, standalone script containing the system prompt, tool logic, and execution loop.

---

## 🤖 Week 2: The CrewAI System
**Goal:** Build a "Financial Research Team" using a professional framework and a cloud-based Brain.

### How It Works
We moved to **CrewAI** to orchestrate a team of two specialized agents who pass tasks to each other.
1.  **The Researcher:**
    * **Role:** Finds hard data.
    * **Tools:**
        * `StockPriceTool` (Custom resilient Python tool for NSE/BSE data).
        * `NewsSearchTool` (DuckDuckGo search for context).
    * **Logic:** Autonomously decides to fetch price *first*, then search for news *second*.
2.  **The Analyst:**
    * **Role:** Synthesizes the Researcher's raw data into a professional summary.
    * **Tools:** None (Pure reasoning agent).

### Key Files
* `crew_gemini.py` - The main entry point. Defines agents, tools, tasks, and the Gemini 2.0 Flash configuration.

---

## ⚡ Installation & Setup

### 1. Prerequisites
* Python 3.10+
* A Google Cloud API Key (for Gemini)

### 2. Install Dependencies
```bash
# Core framework and Google connector
pip install crewai "crewai[google-genai]"

# Tool libraries
pip install yfinance duckduckgo-search
````

### 3\. Environment Configuration

You can set your API key directly in the terminal or inside the `crew_gemini.py` script.

```bash
export GEMINI_API_KEY="your_google_api_key_here"
```

-----

## 🚀 Usage

### Running the Week 1 Agent (Raw Loop)

*Note: Requires a local LLM running on localhost:1234 (e.g., LM Studio).*

```bash
python agent.py
```

  * **Try asking:** "Calculate 50 \* 12" or "What is the price of TATAMOTORS.NS?"

### Running the Week 2 Crew (Gemini + CrewAI)

```bash
python crew_gemini.py
```

  * **Observation:** Watch the terminal to see the `Senior Stock Researcher` autonomously switch between Python code (price) and Web Search (news) before handing off to the Analyst.

-----

## 🧠 Key Learnings

1.  **Tool Resilience:** An agent is only as good as its tools. We learned to make the `StockPriceTool` "smart" (handling `.NS` vs `.BO` suffixes automatically) so the agent doesn't crash on bad data.
2.  **Context Windows Matter:** We migrated from local Llama 3B (which struggled with complex instructions) to **Gemini 2.0 Flash**, which handles massive system prompts with ease.
3.  **Structured Output:** Forcing the LLM to speak JSON (Week 1) is the fundamental trick that makes all Agentic AI possible.

## 🔜 Future Roadmap (Week 3)

  * **Human-in-the-Loop:** Pausing execution to ask the user for clarification (e.g., "Did you mean Tata Steel or Tata Power?").
  * **Memory:** Allowing the agent to remember context across different sessions.

<!-- end list -->

```

[CrewAI Tutorial | Agentic AI Tutorial](https://www.youtube.com/watch?v=G42J2MSKyc8)
This video is relevant because it covers the transition from basic agent concepts to building a full project in CrewAI, mirroring your Week 1 to Week 2 progression.


http://googleusercontent.com/youtube_content/0
```
