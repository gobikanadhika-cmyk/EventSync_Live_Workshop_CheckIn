from database import db
from datetime import datetime


# EVENT MODEL
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.Date, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# PARTICIPANT MODEL
class Participant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)

    checked_in = db.Column(db.Boolean, default=False)
    checkin_time = db.Column(db.DateTime, nullable=True)
    checkout_time = db.Column(db.DateTime, nullable=True)

    # UNIQUE QR CODE
    qr_code = db.Column(db.String(100), unique=True, nullable=True)


# AUDIT LOG MODEL
class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer)
    action = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


# WORKSHOP SESSION MODEL
class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    session_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(20))
    end_time = db.Column(db.String(20))


# SESSION ATTENDANCE MODEL
class SessionAttendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    session_id = db.Column(
        db.Integer,
        db.ForeignKey('session.id'),
        nullable=False
    )

    participant_id = db.Column(
        db.Integer,
        db.ForeignKey('participant.id'),
        nullable=False
    )

    attended = db.Column(db.Boolean, default=False)
    attendance_time = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            'session_id',
            'participant_id',
            name='unique_session_participant'
        ),
    )