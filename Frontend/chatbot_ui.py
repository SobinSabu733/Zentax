import streamlit as st
import requests

API_URL = "http://localhost:5000/chatbot/ask"  # Ensure your Flask chatbot API is running

def show_chatbot():
    st.title("💬 Tax Assistant Chatbot")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    prompt = st.chat_input("Ask your tax-related question...")

    if prompt:
        # Append user input
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # Prepare headers
        headers = {}
        if "token" in st.session_state:
            headers["Authorization"] = f'Bearer {st.session_state["token"]}'

        try:
            # Make request to chatbot API
            response = requests.post(API_URL, json={"question": prompt}, headers=headers, timeout=10)

            if response.status_code == 200:
                response_data = response.json()
                answer = response_data.get("answer", "Sorry, I couldn't understand your question.")

                with st.chat_message("assistant"):
                    st.markdown(answer)

                st.session_state.messages.append({"role": "assistant", "content": answer})

                if not response_data.get("found", True):
                    st.info("📝 This question has been logged for our development team to review.")

            else:
                st.error("❌ Error: Failed to fetch response from the chatbot API.")

        except requests.exceptions.RequestException as e:
            st.error(f"⚠ Error: Could not connect to chatbot API. Ensure the backend is running.\n\n{e}")

# Run chatbot if this file is executed directly
if __name__ == "__main__":
    show_chatbot()