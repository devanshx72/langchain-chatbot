import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
import os

load_dotenv()

# Page config
st.set_page_config(page_title="Basic Chatbot")
st.title("Basic Chatbot")
st.caption("A simple chatbot using Google Gemini via LangChain")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Configuration")
    api_key_input = st.text_input(
        "Google API Key",
        type="password",
        placeholder="Enter your API key here"
    )
    # st.divider()
    st.header("Controls")
    if st.button("Clear chat history"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown("**How this works:**")
    st.caption("Each message you send, the full conversation history is passed to Gemini. That's why it remembers context of chat history.")

api_key = api_key_input or os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,
    google_api_key=api_key
)

for message in st.session_state.messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.write(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.write(message.content)

user_input = st.chat_input("Type your message here...")

if user_input:
    human_message = HumanMessage(content=user_input)
    st.session_state.messages.append(human_message)

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                full_response = ""
                placeholder = st.empty()

                for chunk in llm.stream(st.session_state.messages):
                    full_response += chunk.content
                    placeholder.write(full_response)

                ai_message = AIMessage(content=full_response)
                st.session_state.messages.append(ai_message)
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                st.session_state.messages.pop()