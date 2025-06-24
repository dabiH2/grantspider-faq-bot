import streamlit as st
import os
import sys
import uuid
import pickle
from datetime import datetime
from pathlib import Path

# Add project root to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.langgraph_app import graph
from config.config import get_config

SAVE_DIR = get_config("streamlit", "chat_dir", "chats/")
Path(SAVE_DIR).mkdir(exist_ok=True)

st.set_page_config(
    page_title=get_config("streamlit", "page_title", "GrantSpider FAQ Bot"),
    page_icon=get_config("streamlit", "icon", "🕷️")
)
st.title(get_config("streamlit", "page_title", "🕷️ GrantSpider FAQ Assistant"))
st.markdown("Ask any question about the grant documents.")

# ────────────────────────────────────────────────────────────────
# 🧠 Multi-Chat Session Initialization
# ────────────────────────────────────────────────────────────────
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "active_chat_id" not in st.session_state:
    new_id = str(uuid.uuid4())
    st.session_state.active_chat_id = new_id
    st.session_state.chats[new_id] = {
        "title": f"Chat started {datetime.now().strftime('%H:%M:%S')}",
        "history": [],
        "memory": []
    }

chat = st.session_state.chats[st.session_state.active_chat_id]

# ────────────────────────────────────────────────────────────────
# 🎛️ Sidebar: Chat Controls
# ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("💬 Past Chats")

    for cid, cdata in st.session_state.chats.items():
        if st.button(cdata["title"], key=f"switch_{cid}"):
            st.session_state.active_chat_id = cid
            st.rerun()

    if st.button("➕ Start New Chat"):
        new_id = str(uuid.uuid4())
        st.session_state.chats[new_id] = {
            "title": f"Chat started {datetime.now().strftime('%H:%M:%S')}",
            "history": [],
            "memory": []
        }
        st.session_state.active_chat_id = new_id
        st.rerun()

    st.markdown("---")
    st.markdown("**📝 Rename active chat:**")
    new_title = st.text_input("New title", value=chat["title"], key="rename_input")
    if st.button("Rename"):
        chat["title"] = new_title
        st.rerun()

    st.markdown("---")
    save_path = os.path.join(SAVE_DIR, "chat_history.pkl")
    if st.button("💾 Save All Chats"):
        with open(save_path, "wb") as f:
            pickle.dump(st.session_state.chats, f)
        st.success("Chats saved to disk.")

    if st.button("📂 Load Saved Chats"):
        if os.path.exists(save_path):
            with open(save_path, "rb") as f:
                st.session_state.chats = pickle.load(f)
                st.session_state.active_chat_id = next(iter(st.session_state.chats.keys()))
            st.success("Chats loaded.")
            st.rerun()
        else:
            st.warning("No saved chat file found.")

# ────────────────────────────────────────────────────────────────
# 💬 Chat Message Display
# ────────────────────────────────────────────────────────────────
for msg in chat["history"]:
    with st.chat_message("user" if msg["role"] == "user" else "assistant"):
        st.markdown(msg["content"], unsafe_allow_html=True)

        if msg["role"] == "assistant" and "citations" in msg:
            st.markdown("**🔖 Citations:**")
            for i, c in msg["citations"].items():
                with st.expander(f"[{i}] {c['file']} (page {c['page']})"):
                    st.markdown(f"> {c['content']}")

# ────────────────────────────────────────────────────────────────
# ⌨️ Input + LangGraph Execution
# ────────────────────────────────────────────────────────────────
if user_input := st.chat_input("Type your question..."):
    with st.chat_message("user"):
        st.markdown(user_input)
    chat["history"].append({"role": "user", "content": user_input})

    result = graph.invoke({
        "question": user_input,
        "chat_history": chat["history"]
    })

    with st.chat_message("assistant"):
        st.markdown(result["answer"], unsafe_allow_html=True)

        if "citations" in result:
            st.markdown("**🔖 Citations:**")
            for i, c in result["citations"].items():
                with st.expander(f"[{i}] {c['file']} (page {c['page']})"):
                    st.markdown(f"> {c['content']}")
        else:
            st.markdown("No citations available.")

    chat["history"].append({
        "role": "assistant",
        "content": result["answer"],
        "docs": result.get("docs", []),
        "citations": result.get("citations", {})
    })

    chat["memory"] = result["chat_history"]
