# 1. IMPORTS
import json
from openai import OpenAI
import yfinance as yf

# 2. SETUP CLIENT
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

# 3. DEFINE THE TOOL
def calculate_tool(math_string):
    """
    Takes a mathematical string (e.g., "12 * 15 + 4") and returns the numerical result.
    
    Args:
        math_string (str): A string containing a mathematical expression
        
    Returns:
        float: The numerical result of the expression
        
    Example:
        >>> calculate_tool("12 * 15 + 4")
        184.0
    """
    # Using eval() for prototype - note: not safe for production use with untrusted input
    return eval(math_string)

def get_stock_price(ticker):
    """
    Fetches the current stock price for a given ticker symbol.
    """
    try:
        # Append .NS for NSE (National Stock Exchange of India) if not present
        # This helps because the model might just say "RELIANCE" instead of "RELIANCE.NS"
        if not ticker.endswith(".NS") and not ticker.endswith(".BO") and not ticker.isalpha(): 
             # Simple heuristic: if it looks like a US ticker (all letters), leave it. 
             # But for Indian context, usually we want .NS. 
             # Let's keep it simple: Trust the model's output for now.
             pass 

        stock = yf.Ticker(ticker)
        price = stock.history(period="1d")['Close'].iloc[-1]
        return f"The current price of {ticker} is {price:.2f}"
    except Exception as e:
        return f"Error fetching price for {ticker}. Please ensure the ticker is correct (e.g., AAPL, TATAMOTORS.NS)."

# 4. THE AGENT BRAIN
def run_agent(user_query):
    system_instruction = """
    You are a helpful assistant with access to a calculator tool and a stock price lookup tool.
    
    SCENARIO 1 - Math/Calculation Requests:
    If the user asks you to calculate, solve a math problem, or perform any mathematical operation, 
    you MUST output ONLY this JSON format (no other text):
    {
        "tool": "calculator",
        "expression": "<the mathematical expression to evaluate>"
    }
    
    SCENARIO 2 - Stock Price Requests:
    If the user asks about stock prices, share prices, or the current price of a company's stock,
    you MUST output ONLY this JSON format (no other text):
    {
        "tool": "stock_price",
        "symbol": "<the stock ticker symbol (e.g., TATAMOTORS, AAPL, GOOGL)>"
    }
    
    SCENARIO 3 - Regular Chat/Conversation:
    If the user is just chatting, asking questions, or having a conversation (not requesting calculations or stock prices),
    you MUST output ONLY this JSON format (no other text):
    {
        "tool": "none",
        "reply": "<The actual response to the user goes here.>"
    }
    
    Important: Always respond with valid JSON only. Do not include any explanatory text outside the JSON.
    """

    response = client.chat.completions.create(
        model="local-model",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_query}
        ],
        temperature=0
    )

    # 5. THE NERVOUS SYSTEM (PARSING)
    response_text = response.choices[0].message.content
    
    # Clean up potential markdown formatting from the LLM
    # (Sometimes models wrap JSON in ```json ... ```)
    clean_text = response_text.replace("```json", "").replace("```", "").strip()

    try:
        parsed_response = json.loads(clean_text)
        if parsed_response["tool"] == "calculator":
            result = calculate_tool(parsed_response["expression"])
            print(f"Calculator: {result}")
        elif parsed_response["tool"] == "stock_price":
            result = get_stock_price(parsed_response["symbol"])
            print(f"Stock Price: {result}")
        elif parsed_response["tool"] == "none":
            print(f"Chat: {parsed_response['reply']}")
            
    except json.JSONDecodeError:
        print("Error: The model didn't output valid JSON.")
        print("Raw output:", response_text)

# 6. RUN IT
if __name__ == "__main__":
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        run_agent(user_input)