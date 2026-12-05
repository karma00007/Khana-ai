import streamlit as st
import requests

st.set_page_config(page_title="Kanha AI", page_icon="🔥", layout="centered")

if "is_banned" not in st.session_state:
    st.session_state.is_banned = False

# Prompt load karo
try:
    with open("prompt.txt", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except:
    SYSTEM_PROMPT = "You are [K]."

# ================== ADMIN PANEL ==================
with st.sidebar:
    st.header("⚙️ Admin Panel")
    
    # API Key (OpenRouter)
    api_key = st.text_input("OpenRouter API Key", type="password", value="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")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🟢 Unban", use_container_width=True):
            st.session_state.is_banned = False
            st.success("Active!")
    with col2:
        if st.button("🔴 Ban", use_container_width=True):
            st.session_state.is_banned = True
            st.error("Suspended!")
            
    if st.session_state.is_banned:
        st.warning("⚠️ BANNED")
    else:
        st.info("✅ UNBANNED")

# ================== CHAT LOGIC ==================
st.title("🔥 Kanha AI")

if st.session_state.is_banned:
    st.error("❌ Suspended by Admin.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Type here..."):
    if not api_key:
        st.error("⚠️ Pehle API Key daal!")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            
            # OpenRouter API Call
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://kanha-ai.onrender.com",
                "X-Title": "Kanha AI"
            }
            
            messages = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages
            
            # Nous Hermes uncensored model
            data = {
                "model": "nousresearch/nous-hermes-2-mixtral-8x7b-dpo", 
                "messages": messages
            }
            
            try:
                response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
                if response.status_code == 200:
                    full_response = response.json()["choices"][0]["message"]["content"]
                    message_placeholder.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    st.error(f"API Error: {response.json()}")
            except Exception as e:
                st.error(f"Network Error: {e}")