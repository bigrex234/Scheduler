from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import or_
from app import db
from app.models import User, AvailabilitySlot, Booking, utcnow

student_bp = Blueprint("student", __name__)

@student_bp.before_request
@login_required
def student_only():
    if current_user.role != "student":
        flash("That area is for student accounts.", "error")
        return redirect(url_for("lecturer.dashboard"))

@student_bp.route("/")
def dashboard():
    now = utcnow()
    slots = AvailabilitySlot.query.filter(
        AvailabilitySlot.is_active.is_(True),
        AvailabilitySlot.start_at > now
    ).order_by(AvailabilitySlot.start_at.asc()).limit(30).all()
    bookings = Booking.query.filter_by(student_id=current_user.id).order_by(Booking.created_at.desc()).limit(8).all()
    lecturers = User.query.filter_by(role="lecturer").count()
    return render_template("student_dashboard.html", slots=slots, bookings=bookings, lecturers=lecturers, now=now)

@student_bp.post("/book/<int:slot_id>")
def book(slot_id):
    slot = db.session.get(AvailabilitySlot, slot_id)
    topic = request.form.get("topic", "").strip()
    now = utcnow()
    if not slot or not slot.is_active or slot.start_at <= now:
        flash("That consultation slot is no longer available.", "error")
    elif not topic or len(topic) > 240:
        flash("Add a short consultation topic (up to 240 characters).", "error")
    elif Booking.query.filter_by(student_id=current_user.id, slot_id=slot.id, status="pending").first():
        flash("You already have a pending request for this slot.", "error")
    elif Booking.query.filter_by(slot_id=slot.id, status="approved").first():
        flash("This slot has already been confirmed for another student.", "error")
    else:
        db.session.add(Booking(slot_id=slot.id, student_id=current_user.id, topic=topic, status="pending"))
        db.session.commit()
        flash("Request sent! You’ll see the decision in My bookings.", "success")
    return redirect(url_for("student.dashboard"))

@student_bp.route("/bookings")
def my_bookings():
    bookings = Booking.query.filter_by(student_id=current_user.id).order_by(Booking.created_at.desc()).all()
    return render_template("my_bookings.html", bookings=bookings)
