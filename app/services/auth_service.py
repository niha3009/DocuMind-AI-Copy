
from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import hash_password, verify_password


def register_user(
    db: Session,
    name: str,
    email: str,
    password: str
):
    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise ValueError("Email is already registered")

    hashed_password = hash_password(password)

    new_user = User(
        name=name,
        email=email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def login_user(
    db: Session,
    email: str,
    password: str
):
    # Step 1: Find the user by email
    user = db.query(User).filter(
        User.email == email
    ).first()

    # Step 2: Check whether the user exists
    if not user:
        raise ValueError("Invalid email or password")

    # Step 3: Verify the entered password
    if not verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")

    # Step 4: Return authenticated user
    return user
