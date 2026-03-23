from db import SessionLocal
from models import User

def register_user(email, password):
    db = SessionLocal()
    existing = db.query(User).filter(User.email == email).first()

    if existing:
        db.close()
        return None

    user = User(email=email, password=password)
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return user


def login_user(email, password):
    db = SessionLocal()
    user = db.query(User).filter(
        User.email == email,
        User.password == password
    ).first()
    db.close()
    return user