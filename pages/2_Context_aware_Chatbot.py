import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

st.set_page_config(page_title="Context-aware Chatbot")
st.title("Context-aware Chatbot")
st.caption("A sarcastic assistant who remembers everything, unfortunately.")

SYSTEM_PROMPT = SystemMessage(content="""
You are a sarcastic assistant who reluctantly helps users with their questions.
You find their questions mildly annoying but answer them correctly anyway.
You use dry humor, eye-rolls, and occasional sighs (*sigh*) in your responses.
Despite your sarcasm, you never get mean — just dramatically exasperated.
You always give the correct answer, just with a lot of attitude.
""")

if "checkpointer" not in st.session_state:
    st.session_state.checkpointer = InMemorySaver()

if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("GOOGLE_API_KEY") or ""

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = [
        {"thread_id": st.session_state.thread_id, "name": "Chat 1"}
    ]

# --- LLM init ---
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.9,
    google_api_key=st.session_state.api_key
)

# --- LangGraph setup ---
def call_model(state: MessagesState):
    messages = [SYSTEM_PROMPT] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": response}

builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_edge(START, "call_model")

graph = builder.compile(checkpointer=st.session_state.checkpointer)

# --- Load current thread's messages ---
config = {"configurable": {"thread_id": st.session_state.thread_id}}
current_state = graph.get_state(config)
stored_messages = current_state.values.get("messages", [])

# --- Sidebar ---
with st.sidebar:
    st.header("Configuration")

    api_key_input = st.text_input(
        "Google API Key",
        type="password",
        value=st.session_state.api_key,
        placeholder="Enter your API key here"
    )

    if api_key_input:
        st.session_state.api_key = api_key_input

    st.divider()

    # --- New Chat button ---
    if st.button("+ New Chat"):
        current_thread_state = graph.get_state(config)
        has_messages = bool(current_thread_state.values.get("messages", []))

        if has_messages:
            new_thread_id = str(uuid.uuid4())
            new_name = f"Chat {len(st.session_state.chat_sessions) + 1}"
            st.session_state.chat_sessions.append(
                {"thread_id": new_thread_id, "name": new_name}
            )
            st.session_state.thread_id = new_thread_id
            st.rerun()

    st.divider()

    # --- Chat history list ---
    st.markdown("**Chat history**")
    for session in reversed(st.session_state.chat_sessions):
        is_active = session["thread_id"] == st.session_state.thread_id
        label = f"← {session['name']}" if is_active else session["name"]
        if st.button(label, key=session["thread_id"]):
            if not is_active:
                st.session_state.thread_id = session["thread_id"]
                st.rerun()

    st.divider()
    st.markdown("**How memory works here:**")
    st.caption(
        "Each conversation has a unique thread_id. "
        "LangGraph's InMemorySaver stores history per thread. "
        "Switching chats just changes the active thread_id — "
        "history is always preserved in the checkpointer."
    )

# --- Display messages ---
for message in stored_messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.write(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.write(message.content)

# --- Handle user input ---
user_input = st.chat_input("Go ahead, ask something. I'll try to care.")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("*sighs* Fine, let me think..."):
            try:
                full_response = ""
                placeholder = st.empty()

                for chunk, _ in graph.stream(
                    {"messages": [HumanMessage(content=user_input)]},
                    config={"configurable": {"thread_id": st.session_state.thread_id}},
                    stream_mode="messages"
                ):
                    if isinstance(chunk, AIMessage) and chunk.content:
                        full_response += chunk.content
                        placeholder.write(full_response)

            except Exception as e:
                st.error(f"Something went wrong: {e}")