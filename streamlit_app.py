import streamlit as st
from huggingface_hub import InferenceClient
import json
from weather_service import get_current_weather, compare_weather

# --- Page Config ---
st.set_page_config(page_title="HF Weather Agent", page_icon="🌤️")

st.title("🌤️ Hugging Face Weather Agent")
st.markdown("Powered by `Qwen/Qwen2.5-72B-Instruct` via HF Inference API.")

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("Configuration")
    hf_token = st.text_input("Hugging Face Token", type="password", help="Get one at huggingface.co/settings/tokens")
    if not hf_token:
        st.warning("Please enter your HF Token to proceed.")
        st.stop()

# --- Model Setup ---
# Qwen 2.5 72B is excellent at tool calling
repo_id = "Qwen/Qwen2.5-72B-Instruct" 
client = InferenceClient(token=hf_token)

# --- Tool Definition ---
# HF Inference Client supports OpenAI-compatible tool schemas.
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather for a specific city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {
                        "type": "string",
                        "description": "The name of the city (e.g., 'London', 'Karachi')."
                    }
                },
                "required": ["city_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_weather",
            "description": "Compare current weather between two cities.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_a": {
                        "type": "string",
                        "description": "The name of the first city."
                    },
                    "city_b": {
                        "type": "string",
                        "description": "The name of the second city."
                    }
                },
                "required": ["city_a", "city_b"]
            }
        }
    }
]

# --- Initialize Chat Session ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Display Chat History ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Handle User Input ---
if prompt := st.chat_input("Ask about the weather..."):
    # 1. Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. Call HF Model
    with st.spinner("Thinking..."):
        try:
            messages = st.session_state.messages
            
            # First API Call: intended to see if tool is needed
            response = client.chat_completion(
                model=repo_id,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                max_tokens=500
            )
            
            message = response.choices[0].message
            
            # Check for tool calls
            if message.tool_calls:
                # Add the model's tool call request to history
                st.session_state.messages.append(message)
                
                # Execute tool calls
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    if function_name == "get_current_weather":
                        result = get_current_weather(city_name=arguments.get("city_name"))
                        
                        # Add tool result to history
                        st.session_state.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": function_name,
                            "content": str(result)
                        })

                    elif function_name == "compare_weather":
                        result = compare_weather(city_a=arguments.get("city_a"), city_b=arguments.get("city_b"))
                        
                        # Add tool result to history
                        st.session_state.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": function_name,
                            "content": str(result)
                        })
                
                # Final API Call: Get the final answer integrating tool results
                final_response = client.chat_completion(
                    model=repo_id,
                    messages=st.session_state.messages,
                    tools=tools,
                    max_tokens=500
                )
                
                final_content = final_response.choices[0].message.content
                
                with st.chat_message("assistant"):
                    st.markdown(final_content)
                st.session_state.messages.append({"role": "assistant", "content": final_content})
                
            else:
                # No tool needed, just normal response
                content = message.content
                with st.chat_message("assistant"):
                    st.markdown(content)
                st.session_state.messages.append({"role": "assistant", "content": content})

        except Exception as e:
            st.error(f"An error occurred: {e}")
