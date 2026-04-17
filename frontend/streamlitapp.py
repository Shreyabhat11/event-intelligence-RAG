import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/ask"

st.set_page_config(page_title="Event Intelligence RAG", layout="wide")

st.title("🚨 Event Intelligence RAG System")
st.markdown("Ask questions about incidents, alarms, and operations")

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Input box
query = st.text_input("Enter your query:", placeholder="e.g. How many water leakage events are there?")

if st.button("Submit") and query:
    with st.spinner("Processing..."):
        try:
            response = requests.post(API_URL, json={"query": query})
            answer = response.json()["response"]
        except Exception as e:
            answer = f"Error: {str(e)}"

    # Store chat
    st.session_state.messages.append(("user", query))
    st.session_state.messages.append(("bot", answer))

# Display chat
st.markdown("---")
st.subheader("💬 Conversation")

for role, msg in reversed(st.session_state.messages):
    if role == "user":
        st.markdown(f"**🧑 You:** {msg}")
    else:
        st.markdown(f"**🤖 AI:** {msg}")
