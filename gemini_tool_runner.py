import os
import google.generativeai as genai
from google.api_core import retry

# --- Configuration ---
# You need to set GEMINI_API_KEY in your environment, or hardcode it here (not recommended)
API_KEY = "AIzaSyC8B2lY7dfqGQVc4NXmLc7vNxuVG20VYCE"

if not API_KEY:
    print("Error: GEMINI_API_KEY environment variable not set.")
    print("Please set it with: $env:GEMINI_API_KEY='your_key_here' (PowerShell)")
    exit(1)

genai.configure(api_key=API_KEY)

# --- Define the Tool ---
# This is a simple mock function. In a real scenario, this would call an external API.
def get_weather(location: str):
    """
    Returns the current weather for a given location.
    
    Args:
        location: The city and state, e.g. San Francisco, CA
    """
    print(f"\n[Tool Execution] calling get_weather for: {location}...")
    # Mock data
    weather_data = {
        "london": "rainy and 15 degrees Celsius",
        "new york": "sunny and 20 degrees Celsius",
        "tokyo": "cloudy and 25 degrees Celsius",
        "sydney": "sunny and 30 degrees Celsius",
    }
    
    # Simple look up, default to 'unknown'
    # Handle "New York, NY" -> "new york"
    param_city = location.lower().split(',')[0].strip()
    return weather_data.get(param_city, "unknown weather conditions")

# --- Create the Model with Tools ---
# We enable automatic function calling for simplicity.
# However, for deeper control, we can also manually handle the tool calls.
tools = [get_weather]

model = genai.GenerativeModel(
    model_name='gemini-flash-latest', # Or gemini-1.5-pro
    tools=tools
)

# --- Chat Session (User + Tool Interaction) ---
def run_chat():
    # Activate automatic function calling
    chat = model.start_chat(enable_automatic_function_calling=True)
    
    user_prompt = "What is the weather like in New York and Karachi right now?"
    print(f"User: {user_prompt}")
    
    response = chat.send_message(user_prompt)
    
    print("-" * 50)
    print(f"Gemini: {response.text}")
    print("-" * 50)
    
    # Let's try another one that depends on the conversation history
    follow_up = "Which one is warmer?"
    print(f"User: {follow_up}")
    
    response = chat.send_message(follow_up)
    print(f"Gemini: {response.text}")
    print("-" * 50)

if __name__ == "__main__":
    run_chat()
