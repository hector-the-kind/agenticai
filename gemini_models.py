import os
import google.generativeai as genai

# 1. Setup
os.environ["GEMINI_API_KEY"] = "AIzaSyAW3FPivjMndcNCC3Yu309GrXRsG0UUBQ8"
genai.configure(api_key=os.environ["AIzaSyAW3FPivjMndcNCC3Yu309GrXRsG0UUBQ8"])

# 2. Ask Google for the list
print("Fetching available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")
