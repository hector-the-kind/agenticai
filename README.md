Here is a comprehensive `README.md` for your Week 1 project. It documents exactly what you built: a raw, zero-framework AI agent that connects a local LLM to Python tools.

You can save this as `README.md` in your project folder.

-----

````markdown
# 🤖 Agentic AI Week 1: The Raw Agent Loop

This repository contains the code for **Week 1** of learning Agentic AI. The goal of this project was to demystify "Agents" by building one from scratch in Python, without relying on high-level frameworks like LangChain or CrewAI.

It implements a manual **"Brain-Hand-Nervous System"** architecture where an LLM decides which Python function to call based on user input.

## 🎯 What This Agent Does
This agent is a **Multi-Tool Router**. It listens to natural language and routes the request to one of three "lanes":
1.  **Calculator Tool:** Solves mathematical expressions (e.g., "55 * 12").
2.  **Stock Market Tool:** Fetches live BSE/NSE stock prices using `yfinance`.
3.  **Chat Mode:** Handles general conversation when no tools are needed.

## 🛠️ Tech Stack & Prerequisites
* **Python 3.10+**
* **LM Studio:** Running a local LLM server (mimicking OpenAI API).
* **Model Used:** Llama 3.2 3B Instruct (Recommended for speed/logic balance).
* **Libraries:**
    * `openai` (To communicate with the local server).
    * `yfinance` (To fetch live stock data).

## 🚀 Installation & Setup

### 1. Set up the "Local Brain"
1.  Download and install **LM Studio**.
2.  Search for and download `Llama 3.2 3B Instruct`.
3.  Go to the **Local Server** tab.
4.  Start the server (ensure it is running on `http://localhost:1234`).

### 2. Install Python Dependencies
Open your terminal and run:
```bash
pip install openai yfinance
````

### 3\. Run the Agent

```bash
python agent.py
```

## 🧠 How It Works (The Logic)

This project avoids "magic" code. The logic flow is explicitly written in `agent.py`:

1.  **System Instruction (The Job Description):**
    We force the LLM to output **JSON only**. We give it specific schemas for when it wants to calculate, check stocks, or chat.

2.  **The Nervous System (Parsing):**
    The script captures the LLM's raw text response and uses `json.loads()` to convert it into a Python dictionary.

3.  **The Routing Layer:**
    A simple `if/elif` block checks the `tool` key in the JSON:

      * If `tool == "calculator"` → Run `eval()`.
      * If `tool == "stock_price"` → Run `yfinance`.
      * If `tool == "none"` → Print the reply.

## 🧪 Example Usage

Once the script is running, try these inputs:

| Intent | Input Query | Agent Action |
| :--- | :--- | :--- |
| **Math** | "Calculate 150 divided by 5." | Extracts "150/5", calculates result, prints `30.0`. |
| **Stocks** | "What is the price of TATAMOTORS.NS?" | Calls Yahoo Finance API, returns live INR price. |
| **Chat** | "What is your purpose?" | Returns a text response explaining it is an AI assistant. |

## ⚠️ Important Notes

  * **JSON Fragility:** Since we are parsing raw text, the model *must* output valid JSON. We use `temperature=0` to make the model as deterministic as possible to prevent syntax errors.
  * **Stock Tickers:** For Indian stocks, you often need the `.NS` (NSE) or `.BO` (BSE) suffix (e.g., `RELIANCE.NS`) for `yfinance` to find them.

## 🔜 What's Next (Week 2)

The manual `if/elif` loop is great for understanding, but hard to scale.
**Week 2** involves moving to **CrewAI**, where we will build a team of agents (Researcher + Analyst) that can collaborate and pass information automatically.

```
```