import streamlit as st
import requests

st.set_page_config(page_title="Jusbook Chatbot", page_icon="🤖")
st.title("🤖 Jusbook Chatbot")
st.write("Ask me about slots, services, contact info, or book a slot!")

if "messages" not in st.session_state:
    st.session_state.messages = []

backend_url = "http://127.0.0.1:8000/chat"

# Function to handle send button
def send_message():
    user_message = st.session_state.user_input
    if not user_message.strip():
        return
    try:
        resp = requests.post(backend_url, json={"message": user_message, "user_name": "You"})
        if resp.status_code == 200:
            bot_reply = resp.json().get("reply", "")
            st.session_state.messages.append(("You", user_message))
            st.session_state.messages.append(("Bot", bot_reply))
        else:
            st.error("Error from backend")
    except Exception as e:
        st.error(f"Failed to connect to backend: {e}")
    # Clear input safely using callback
    st.session_state.user_input = ""

# Input box with send button callback
st.text_input("You:", key="user_input", on_change=send_message)

# Display chat history
for sender, msg in st.session_state.messages:
    align = "right" if sender == "You" else "left"
    bg_color = "#DCF8C6" if sender == "You" else "#F1F0F0"
    st.markdown(
        f"""
        <div style="
            background-color:{bg_color};
            padding:10px;
            border-radius:10px;
            margin:5px 0px;
            max-width:70%;
            text-align:{align};
        ">
        <b>{'🧑' if sender=='You' else '🤖'} {sender}:</b> {msg}
        </div>
        """,
        unsafe_allow_html=True
    )
