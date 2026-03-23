import streamlit as st
from db import Base, engine
from auth import register_user, login_user
from chat_db import (
    create_chat,
    get_user_chats,
    get_chat_messages,
    save_message,
    update_chat_title
)
from chat_service import get_response

# Create tables
Base.metadata.create_all(bind=engine)

# ---------------- SESSION STATE ----------------
if "user" not in st.session_state:
    st.session_state.user = None
if "chat_id" not in st.session_state:
    st.session_state.chat_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "page" not in st.session_state:
    st.session_state.page = "Login"

# ---------------- SIDEBAR ----------------
st.sidebar.title("🤖 AI Chatbot")

if not st.session_state.user:
    menu = ["Register", "Login"]

    selected = st.sidebar.radio(
        "Menu",
        menu,
        index=menu.index(st.session_state.page)
    )

    if selected != st.session_state.page:
        st.session_state.page = selected
        st.rerun()

else:
    st.sidebar.success(f"Logged in as:\n{st.session_state.user.email}")

    # ➕ New Chat
    if st.sidebar.button("➕ New Chat", use_container_width=True):
        chat = create_chat(st.session_state.user.id)
        st.session_state.chat_id = chat.id
        st.session_state.messages = []
        st.rerun()

    # 💬 Chat List
    st.sidebar.markdown("### 💬 Chats")
    chats = get_user_chats(st.session_state.user.id)
    active_chat_id = st.session_state.chat_id

    for c in chats:
        title = c.title if c.title else "New Chat"
        label = f"🟢 {title}" if c.id == active_chat_id else f"⚪ {title}"

        if st.sidebar.button(label, use_container_width=True):
            st.session_state.chat_id = c.id
            msgs = get_chat_messages(c.id)
            st.session_state.messages = [
                {"role": m.role, "content": m.content}
                for m in msgs if m.content
            ]
            st.rerun()

    # 🚪 Logout
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.chat_id = None
        st.session_state.messages = []
        st.session_state.page = "Login"
        st.rerun()

# ---------------- REGISTER ----------------
if st.session_state.page == "Register":
    st.title("📝 Register")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Register"):
        user = register_user(email, password)
        if user:
            st.success("✅ Registered successfully! Redirecting to Login...")

            st.session_state.page = "Login"

            st.rerun()
        else:
            st.error("❌ User already exists")

# ---------------- LOGIN ----------------
elif st.session_state.page == "Login":
    st.title("🔐 Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(email, password)
        if user:
            st.session_state.user = user

            chats = get_user_chats(user.id)
            if chats:
                last_chat = chats[-1]
                st.session_state.chat_id = last_chat.id
                msgs = get_chat_messages(last_chat.id)
                st.session_state.messages = [
                    {"role": m.role, "content": m.content}
                    for m in msgs if m.content
                ]
            else:
                st.session_state.messages = []

            st.session_state.page = "Chat"
            st.rerun()
        else:
            st.error("❌ Invalid credentials")

# ---------------- CHAT ----------------
elif st.session_state.user:

    st.title("💬 Chat Assistant")

    # Show messages
    for msg in st.session_state.messages:
        if msg["content"]:
            st.chat_message(msg["role"]).write(msg["content"])

    # Chat input
    user_input = st.chat_input("Type your message...")

    if user_input and user_input.strip():

        if not st.session_state.chat_id:
            st.error("⚠️ Click ➕ New Chat first")
            st.stop()

        # Save user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        save_message(st.session_state.chat_id, "user", user_input)

        # Auto-title from first message
        if len(st.session_state.messages) == 1:
            title = user_input[:40]
            update_chat_title(st.session_state.chat_id, title)

        # Get AI reply
        with st.spinner("🤖 Thinking..."):
            reply = get_response(st.session_state.messages)

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })
        save_message(st.session_state.chat_id, "assistant", reply)

        st.rerun()