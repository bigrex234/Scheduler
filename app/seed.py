from datetime import datetime, timedelta
from app import db
from app.models import User, AvailabilitySlot

def seed_demo():
    lecturer = User.query.filter_by(email="lecturer@demo.com").first()
    if not lecturer:
        lecturer = User(name="Dr. Alex Morgan", email="lecturer@demo.com", role="lecturer")
        lecturer.set_password("DemoPass123!")
        db.session.add(lecturer)
    student = User.query.filter_by(email="student@demo.com").first()
    if not student:
        student = User(name="Jamie Student", email="student@demo.com", role="student")
        student.set_password("DemoPass123!")
        db.session.add(student)
    db.session.commit()
    if not AvailabilitySlot.query.filter_by(lecturer_id=lecturer.id).first():
        base = datetime.now().replace(second=0, microsecond=0) + timedelta(days=1)
        for day, hour in [(1, 9), (1, 11), (2, 13), (3, 10)]:
            start = base + timedelta(days=day-1)
            start = start.replace(hour=hour, minute=0)
            db.session.add(AvailabilitySlot(lecturer_id=lecturer.id, start_at=start, end_at=start+timedelta(minutes=20)))
        db.session.commit()
