

from getpass import getpass

from sqlmodel import Session, select
from pwdlib import PasswordHash

from backend.database import engine
from backend.models import User

password_hash = PasswordHash.recommended()

email = input("Enter your admin email: ").strip().lower()
new_password = getpass("Enter your new admin password: ")

if len(new_password) < 8:
    print("Password must have at least 8 characters.")
else:
    with Session(engine) as session:
        admin = session.exec(
            select(User).where(User.email == email)
        ).first()

        if not admin:
            print("No account found with this email.")
        elif admin.role != "admin":
            print("This account is not an admin account.")
        else:
            admin.password_hash = password_hash.hash(new_password)
            session.add(admin)
            session.commit()
            print("Admin password reset successfully!")
