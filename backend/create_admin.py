
from getpass import getpass

from sqlmodel import Session, select
from pwdlib import PasswordHash

from backend.database import engine, create_db_and_tables
from backend.models import User

password_hash = PasswordHash.recommended()


def create_admin():
    create_db_and_tables()

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password: ")

    if not name or not email:
        print("Name and email cannot be empty.")
        return

    if len(password) < 8:
        print("Password must have at least 8 characters.")
        return

    with Session(engine) as session:
        existing_user = session.exec(
            select(User).where(User.email == email)
        ).first()

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=password_hash.hash(password),
            role="admin"
        )

        session.add(admin)
        session.commit()

        print("Admin account created successfully!")


if __name__ == "__main__":
    create_admin()
