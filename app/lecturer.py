from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import and_
from app import db
from app.models import AvailabilitySlot, Booking, utcnow

lecturer_bp = Blueprint("lecturer", __name__)

@lecturer_bp.before_request
@login_required
def lecturer_only():
    if current_user.role != "lecturer":
        flash("That area is for lecturer accounts.", "error")
        return redirect(url_for("student.dashboard"))

@lecturer_bp.route("/")
def dashboard():
    now = utcnow()
    slots = AvailabilitySlot.query.filter_by(lecturer_id=current_user.id).order_by(AvailabilitySlot.start_at.asc()).all()
    requests = Booking.query.join(AvailabilitySlot).filter(
        AvailabilitySlot.lecturer_id == current_user.id,
        Booking.status == "pending"
    ).order_by(Booking.created_at.asc()).all()
    total = Booking.query.join(AvailabilitySlot).filter(AvailabilitySlot.lecturer_id == current_user.id).count()
    return render_template("lecturer_dashboard.html", slots=slots, requests=requests, total=total, now=now)

@lecturer_bp.post("/slots")
def create_slot():
    date = request.form.get("date", "")
    start = request.form.get("start", "")
    end = request.form.get("end", "")
    try:
        start_at = datetime.strptime(f"{date} {start}", "%Y-%m-%d %H:%M")
        end_at = datetime.strptime(f"{date} {end}", "%Y-%m-%d %H:%M")
        if start_at <= utcnow() or end_at <= start_at:
            raise ValueError()
        overlap = AvailabilitySlot.query.filter(
            AvailabilitySlot.lecturer_id == current_user.id,
            AvailabilitySlot.is_active.is_(True),
            AvailabilitySlot.start_at < end_at,
            AvailabilitySlot.end_at > start_at
        ).first()
        if overlap:
            flash("That time overlaps another active slot.", "error")
        else:
            db.session.add(AvailabilitySlot(lecturer_id=current_user.id, start_at=start_at, end_at=end_at))
            db.session.commit()
            flash("Availability published. Students can now request this time.", "success")
    except ValueError:
        flash("Choose a valid future date and an end time after the start time.", "error")
    return redirect(url_for("lecturer.dashboard"))

@lecturer_bp.post("/slots/<int:slot_id>/toggle")
def toggle_slot(slot_id):
    slot = db.session.get(AvailabilitySlot, slot_id)
    if not slot or slot.lecturer_id != current_user.id:
        flash("Slot not found.", "error")
    elif slot.approved_booking:
        flash("A confirmed appointment's slot cannot be removed.", "error")
    else:
        slot.is_active = not slot.is_active
        db.session.commit()
        flash("Slot updated.", "success")
    return redirect(url_for("lecturer.dashboard"))

@lecturer_bp.post("/requests/<int:booking_id>/<decision>")
def decide(booking_id, decision):
    booking = db.session.get(Booking, booking_id)
    if not booking or booking.slot.lecturer_id != current_user.id:
        flash("Request not found.", "error")
    elif decision not in ("approve", "decline") or booking.status != "pending":
        flash("This request can no longer be changed.", "error")
    elif decision == "approve" and Booking.query.filter_by(slot_id=booking.slot_id, status="approved").first():
        flash("Another request has already been approved for this slot.", "error")
    else:
        booking.status = "approved" if decision == "approve" else "declined"
        db.session.commit()
        flash("Request " + ("approved." if decision == "approve" else "declined."), "success")
    return redirect(url_for("lecturer.dashboard"))
