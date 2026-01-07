
import os
from google import genai
from dotenv import load_dotenv

# Explicitly load from the current directory
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path, override=True)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY not found in .env")
    exit(1)

client = genai.Client(api_key=api_key)

print("Fetching available models...")
try:
    # The SDK method might vary slightly, let's try the standard list_models
    # For google-genai SDK (new V2 SDK)
    for model in client.models.list(config={"page_size": 100}): 
        print(f"Model: {model.name}")
        
except Exception as e:
    print(f"Error listing models: {e}")
    # Fallback for google-generativeai (older SDK) if the above fails
    try:
        import google.generativeai as genai_old
        genai_old.configure(api_key=api_key)
        for m in genai_old.list_models():
            print(f"Old SDK Model: {m.name}")
    except Exception as e2:
        print(f"Error with old SDK too: {e2}")
