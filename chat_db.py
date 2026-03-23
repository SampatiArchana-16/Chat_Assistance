from db import SessionLocal
from models import ChatSession, Message

# ✅ CREATE NEW CHAT
def create_chat(user_id):
    db = SessionLocal()
    chat = ChatSession(user_id=user_id, title="New Chat")
    db.add(chat)
    db.commit()
    db.refresh(chat)
    db.close()
    return chat


def get_user_chats(user_id):
    db = SessionLocal()
    chats = db.query(ChatSession).filter(ChatSession.user_id == user_id).all()
    db.close()
    return chats


def get_chat_messages(chat_id):
    db = SessionLocal()
    msgs = db.query(Message)\
        .filter(Message.chat_id == chat_id)\
        .order_by(Message.id.asc())\
        .all()
    db.close()
    return msgs


def save_message(chat_id, role, content):
    if not content:
        return

    db = SessionLocal()
    msg = Message(chat_id=chat_id, role=role, content=content)
    db.add(msg)
    db.commit()
    db.close()


def delete_chat(chat_id):
    db = SessionLocal()
    db.query(Message).filter(Message.chat_id == chat_id).delete()
    db.query(ChatSession).filter(ChatSession.id == chat_id).delete()
    db.commit()
    db.close()


def update_chat_title(chat_id, title):
    db = SessionLocal()
    chat = db.query(ChatSession).filter(ChatSession.id == chat_id).first()
    if chat:
        chat.title = title[:40]
        db.commit()
    db.close()