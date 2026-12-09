
import streamlit as st
import requests

st.set_page_config(
    page_title="PDF RAG Chatbot",
    page_icon="📚",
    layout="centered"
)

st.title("📚 PDF RAG Chatbot")
st.write("Ask questions about your PDF.")

# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Question input
question = st.chat_input("Ask something about your PDF...")

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Connect to Flask
    try:
        response = requests.post(
            "http://127.0.0.1:5000/ask",
            json={"question": question},
            timeout=120
        )

        if response.ok:
            answer = response.json()["answer"]
        else:
            answer = response.json().get("error", "Backend error")

    except requests.exceptions.RequestException:
        answer = "Could not connect to Flask. Please check whether Flask is running."

    # Display AI answer
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):
        st.markdown(answer)
