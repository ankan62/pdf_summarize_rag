
import streamlit as st
import requests
import os

st.set_page_config(
    page_title="PDF RAG Chatbot",
    page_icon="📚"
)

st.title("📚 Chat with your PDF")

API_URL = "http://127.0.0.1:5000"



# API_URL = os.getenv(
#     "BACKEND_URL",
#     "http://127.0.0.1:5000"
# ).rstrip("/")

if "uploaded" not in st.session_state:
    st.session_state.uploaded = False

if "messages" not in st.session_state:
    st.session_state.messages = []


# PDF upload section
st.subheader("Upload your document")

uploaded_file = st.file_uploader(
    "Choose a PDF",
    type=["pdf"]
)

if st.button("Process PDF", disabled=uploaded_file is None):

    with st.spinner("Processing your PDF..."):

        try:
            response = requests.post(
                f"{API_URL}/upload",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                },
                timeout=300
            )

            if response.ok:
                data = response.json()

                st.session_state.uploaded = True
                st.session_state.messages = []

                st.success(
                    f"PDF processed! {data['chunks']} chunks created."
                )

            else:
                st.error(response.json().get("error", "Upload failed"))

        except requests.exceptions.RequestException as e:
            st.error(f"Backend connection failed: {e}")


st.divider()

# Chat section
st.subheader("Ask questions")

if not st.session_state.uploaded:
    st.info("Upload and process a PDF before asking questions.")

else:

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask something about your PDF...")

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        timeout=120
                    )

                    if response.ok:
                        answer = response.json()["answer"]
                    else:
                        answer = response.json().get(
                            "error", "Something went wrong."
                        )

                except requests.exceptions.RequestException:
                    answer = "Could not connect to Flask."

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })
