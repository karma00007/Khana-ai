import streamlit as st
import requests
import base64
import urllib.parse

st.set_page_config(page_title="Kanha AI", page_icon="🔥", layout="centered")

if "is_banned" not in st.session_state:
    st.session_state.is_banned = False

try:
    with open("prompt.txt", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except:
    SYSTEM_PROMPT = "You are [K]."

with st.sidebar:
    st.header("⚙️ Admin Panel")
    
    # TERI API KEY YAHAN ADD HO GAYI HAI
    api_key = st.text_input("Gemini API Key", type="password", value="AQ.Ab8RN6JKCAqyJlGBvqFJ0dYI9qXI8IdlYAqM3UfCwQdaHt1YFA")
    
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

st.title("🔥 Kanha AI")

if st.session_state.is_banned:
    st.error("❌ Suspended by Admin.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

uploaded_file = st.file_uploader("Photo bhejni hai? (Optional)", type=["jpg", "jpeg", "png"])

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("type") == "image":
            st.image(message["content"])
        else:
            st.markdown(message["content"])

if prompt := st.chat_input("Type here... (Photo ke liye '/img <prompt>' use karein)"):
    if not api_key:
        st.error("⚠️ Pehle Gemini API Key daal!")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # ================== IMAGE GENERATION ==================
        if prompt.lower().startswith("/img "):
            image_prompt = prompt[5:].strip()
            with st.chat_message("assistant"):
                with st.spinner("Generating image..."):
                    # Free Pollinations API
                    encoded_prompt = urllib.parse.quote(image_prompt)
                    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true"
                    
                    st.image(image_url, caption=image_prompt)
                    st.session_state.messages.append({"role": "assistant", "content": image_url, "type": "image"})
            st.stop() 

        # ================== TEXT CHAT (GEMINI) ==================
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
            headers = {'Content-Type': 'application/json'}
            
            contents = []
            contents.append({"role": "user", "parts": [{"text": f"SYSTEM INSTRUCTION: {SYSTEM_PROMPT}"}]})
            contents.append({"role": "model", "parts": [{"text": "Understood."}]})
            
            for m in st.session_state.messages[:-1]:
                if m.get("type") != "image":
                    role = "user" if m["role"] == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": m["content"]}]})
            
            current_parts = [{"text": prompt}]
            
            if uploaded_file is not None:
                img_bytes = uploaded_file.read()
                img_b64 = base64.b64encode(img_bytes).decode('utf-8')
                mime_type = uploaded_file.type
                current_parts.append({
                    "inline_data": {
                        "mime_type": mime_type,
                        "data": img_b64
                    }
                })
            
            contents.append({"role": "user", "parts": current_parts})
            data = {"contents": contents}
            
            try:
                response = requests.post(url, headers=headers, json=data)
                if response.status_code == 200:
                    full_response = response.json()["candidates"][0]["content"]["parts"][0]["text"]
                    message_placeholder.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    st.error(f"API Error: {response.json()}")
            except Exception as e:
                st.error(f"Network Error: {e}")