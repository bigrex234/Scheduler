"""Create a lecturer account locally. Run: python scripts/create_lecturer.py"""
from getpass import getpass
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    name = input("Lecturer full name: ").strip()
    email = input("Lecturer email: ").strip().lower()
    password = getpass("Temporary password (8+ chars): ")
    if len(name) < 2 or "@" not in email or len(password) < 8:
        raise SystemExit("Invalid name/email or password too short.")
    if User.query.filter_by(email=email).first():
        raise SystemExit("That email already exists.")
    user = User(name=name, email=email, role="lecturer")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    print(f"Created lecturer account for {email}")
