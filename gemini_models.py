import os
import google.generativeai as genai

# 1. Setup
os.environ["GEMINI_API_KEY"] = "AIzaSyBb6fbhFjXuz4ME-vcFY6THx1uwf2DKtVc"
genai.configure(api_key=os.environ["GEMINI_API_KEY"])

# 2. Ask Google for the list
print("Fetching available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")