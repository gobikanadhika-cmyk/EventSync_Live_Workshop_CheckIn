import os
import csv
import io
import uuid
import qrcode

from datetime import datetime, date

from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    redirect,
    url_for,
    make_response
)

from config import Config
from database import db, init_db

from models import (
    Event,
    Participant,
    AuditLog,
    Session,
    SessionAttendance
)


# --------------------------------------------------
# FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)
app.config.from_object(Config)

init_db(app)


# --------------------------------------------------
# QR CODE FOLDER
# --------------------------------------------------

QR_FOLDER = os.path.join(
    app.static_folder,
    "qr_codes"
)

os.makedirs(QR_FOLDER, exist_ok=True)


# --------------------------------------------------
# QR CODE GENERATION FUNCTION
# --------------------------------------------------

def generate_qr_code(participant):

    if not participant.qr_code:
        participant.qr_code = uuid.uuid4().hex

    filename = f"participant_{participant.id}.png"

    filepath = os.path.join(
        QR_FOLDER,
        filename
    )

    qr = qrcode.make(participant.qr_code)
    qr.save(filepath)

    return filename


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route('/')
def index():

    return render_template('index.html')


@app.route('/api/dashboard')
def api_dashboard():

    total_events = Event.query.count()

    total_participants = Participant.query.count()

    checked_in = Participant.query.filter_by(
        checked_in=True
    ).count()

    total_capacity = db.session.query(
        db.func.sum(Event.capacity)
    ).scalar() or 0

    available_seats = max(
        total_capacity - total_participants,
        0
    )

    return jsonify({
        'totalEvents': total_events,
        'totalParticipants': total_participants,
        'checkedIn': checked_in,
        'availableSeats': available_seats
    })


# --------------------------------------------------
# EVENTS
# --------------------------------------------------

@app.route('/events')
def events():

    all_events = Event.query.order_by(
        Event.id.desc()
    ).all()

    return render_template(
        'events.html',
        events=all_events
    )


@app.route('/create-event', methods=['POST'])
def create_event():

    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    event_date = request.form.get('date', '')
    capacity = request.form.get('capacity', '')

    if not name or not event_date or not capacity:
        return "Please fill all required event details", 400

    try:
        parsed_date = date.fromisoformat(event_date)
        parsed_capacity = int(capacity)

        if parsed_capacity <= 0:
            return "Capacity must be greater than zero", 400

    except ValueError:
        return "Invalid date or capacity", 400

    new_event = Event(
        name=name,
        description=description,
        date=parsed_date,
        capacity=parsed_capacity
    )

    db.session.add(new_event)
    db.session.commit()

    return redirect(url_for('events'))


@app.route('/event/<int:event_id>')
def event_details(event_id):

    event = Event.query.get_or_404(event_id)

    participants = Participant.query.filter_by(
        event_id=event_id
    ).all()

    sessions = Session.query.filter_by(
        event_id=event_id
    ).all()

    return render_template(
        'event_details.html',
        event=event,
        participants=participants,
        sessions=sessions
    )


# --------------------------------------------------
# PARTICIPANT REGISTRATION
# --------------------------------------------------

@app.route('/register-participant/<int:event_id>', methods=['POST'])
def register_participant(event_id):

    event = Event.query.get_or_404(event_id)

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        return "Name and email are required", 400

    participant_count = Participant.query.filter_by(
        event_id=event_id
    ).count()

    if participant_count >= event.capacity:
        return "Event capacity is full", 400

    participant = Participant(
        name=name,
        email=email,
        event_id=event_id,
        qr_code=uuid.uuid4().hex
    )

    db.session.add(participant)
    db.session.commit()

    generate_qr_code(participant)

    db.session.commit()

    return redirect(
        url_for('event_details', event_id=event_id)
    )


# --------------------------------------------------
# GENERATE MISSING QR CODES
# --------------------------------------------------

@app.route('/generate-missing-qr/<int:event_id>', methods=['POST'])
def generate_missing_qr(event_id):

    Event.query.get_or_404(event_id)

    participants = Participant.query.filter_by(
        event_id=event_id
    ).all()

    for participant in participants:

        filename = f"participant_{participant.id}.png"

        filepath = os.path.join(
            QR_FOLDER,
            filename
        )

        if not participant.qr_code:
            participant.qr_code = uuid.uuid4().hex

        if not os.path.exists(filepath):
            generate_qr_code(participant)

    db.session.commit()

    return redirect(
        url_for('event_details', event_id=event_id)
    )


# --------------------------------------------------
# NORMAL CHECK-IN
# --------------------------------------------------

@app.route('/check-in/<int:participant_id>', methods=['POST'])
def check_in(participant_id):

    participant = Participant.query.get_or_404(
        participant_id
    )

    if participant.checked_in:
        return "Participant is already checked in", 400

    participant.checked_in = True
    participant.checkin_time = datetime.utcnow()

    log = AuditLog(
        participant_id=participant.id,
        action="Manual Check-In"
    )

    db.session.add(log)
    db.session.commit()

    return redirect(
        url_for(
            'event_details',
            event_id=participant.event_id
        )
    )


# --------------------------------------------------
# CHECK-OUT
# --------------------------------------------------

@app.route('/check-out/<int:participant_id>', methods=['POST'])
def check_out(participant_id):

    participant = Participant.query.get_or_404(
        participant_id
    )

    if not participant.checked_in:
        return "Participant is not checked in", 400

    participant.checked_in = False
    participant.checkout_time = datetime.utcnow()

    log = AuditLog(
        participant_id=participant.id,
        action="Check-Out"
    )

    db.session.add(log)
    db.session.commit()

    return redirect(
        url_for(
            'event_details',
            event_id=participant.event_id
        )
    )


# --------------------------------------------------
# QR SCANNER PAGE
# --------------------------------------------------

@app.route('/qr-scanner/<int:event_id>')
def qr_scanner(event_id):

    event = Event.query.get_or_404(event_id)

    return render_template(
        'qr_scanner.html',
        event_id=event.id
    )


# --------------------------------------------------
# QR SCAN CHECK-IN
# --------------------------------------------------

@app.route('/qr-checkin/<int:event_id>', methods=['POST'])
def qr_checkin(event_id):

    Event.query.get_or_404(event_id)

    qr_code = request.form.get(
        'qr_code',
        ''
    ).strip()

    if not qr_code:
        return "Invalid QR Code", 400

    participant = Participant.query.filter_by(
        qr_code=qr_code,
        event_id=event_id
    ).first()

    if not participant:
        return "Participant not found for this event", 404

    if participant.checked_in:
        return "Participant is already checked in", 400

    participant.checked_in = True
    participant.checkin_time = datetime.utcnow()

    log = AuditLog(
        participant_id=participant.id,
        action="QR Check-In"
    )

    db.session.add(log)
    db.session.commit()

    return redirect(
        url_for(
            'event_details',
            event_id=event_id
        )
    )


# --------------------------------------------------
# ATTENDANCE REPORT
# --------------------------------------------------

@app.route('/attendance-report/<int:event_id>')
def attendance_report(event_id):

    event = Event.query.get_or_404(event_id)

    participants = Participant.query.filter_by(
        event_id=event_id
    ).all()

    total = len(participants)

    checked_in = sum(
        1 for p in participants if p.checked_in
    )

    not_checked_in = total - checked_in

    checked_out = sum(
        1 for p in participants if p.checkout_time is not None
    )

    return render_template(
        'attendance_report.html',
        event=event,
        participants=participants,
        total=total,
        checked_in=checked_in,
        not_checked_in=not_checked_in,
        checked_out=checked_out
    )


# --------------------------------------------------
# DOWNLOAD CSV REPORT
# --------------------------------------------------

@app.route('/download-attendance/<int:event_id>')
def download_attendance_csv(event_id):

    event = Event.query.get_or_404(event_id)

    participants = Participant.query.filter_by(
        event_id=event_id
    ).all()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        'Participant ID',
        'Name',
        'Email',
        'Status',
        'Check-In Time',
        'Check-Out Time'
    ])

    for participant in participants:

        status = (
            'Checked In'
            if participant.checked_in
            else 'Not Checked In'
        )

        writer.writerow([
            participant.id,
            participant.name,
            participant.email,
            status,
            participant.checkin_time,
            participant.checkout_time
        ])

    response = make_response(output.getvalue())

    response.headers['Content-Disposition'] = (
        f'attachment; filename=event_{event_id}_attendance.csv'
    )

    response.headers['Content-Type'] = 'text/csv'

    return response


# --------------------------------------------------
# CREATE WORKSHOP SESSION
# --------------------------------------------------

@app.route('/create-session/<int:event_id>', methods=['POST'])
def create_session(event_id):

    Event.query.get_or_404(event_id)

    title = request.form.get('title', '').strip()
    session_date = request.form.get('session_date', '')
    start_time = request.form.get('start_time', '')
    end_time = request.form.get('end_time', '')

    if not title or not session_date:
        return "Session title and date are required", 400

    try:
        parsed_date = date.fromisoformat(session_date)
    except ValueError:
        return "Invalid session date", 400

    new_session = Session(
        event_id=event_id,
        title=title,
        session_date=parsed_date,
        start_time=start_time,
        end_time=end_time
    )

    db.session.add(new_session)
    db.session.commit()

    return redirect(
        url_for(
            'event_details',
            event_id=event_id
        )
    )


# --------------------------------------------------
# SESSION DETAILS
# --------------------------------------------------

@app.route('/session/<int:session_id>')
def session_details(session_id):

    workshop_session = Session.query.get_or_404(
        session_id
    )

    event = Event.query.get_or_404(
        workshop_session.event_id
    )

    participants = Participant.query.filter_by(
        event_id=event.id
    ).all()

    attendance_records = SessionAttendance.query.filter_by(
        session_id=session_id
    ).all()

    attendance_status = {
        record.participant_id: record
        for record in attendance_records
    }

    return render_template(
        'session_details.html',
        session=workshop_session,
        event=event,
        participants=participants,
        attendance_records=attendance_records,
        attendance_status=attendance_status
    )


# --------------------------------------------------
# SESSION ATTENDANCE
# --------------------------------------------------

@app.route(
    '/session-attendance/<int:session_id>/<int:participant_id>',
    methods=['POST']
)
def session_attendance(session_id, participant_id):

    workshop_session = Session.query.get_or_404(
        session_id
    )

    participant = Participant.query.get_or_404(
        participant_id
    )

    if participant.event_id != workshop_session.event_id:
        return "Participant does not belong to this event", 400

    existing_record = SessionAttendance.query.filter_by(
        session_id=session_id,
        participant_id=participant_id
    ).first()

    if existing_record:
        return "Attendance already marked", 400

    attendance = SessionAttendance(
        session_id=session_id,
        participant_id=participant_id,
        attended=True,
        attendance_time=datetime.utcnow()
    )

    db.session.add(attendance)

    log = AuditLog(
        participant_id=participant.id,
        action=f"Session Attendance: {workshop_session.title}"
    )

    db.session.add(log)
    db.session.commit()

    return redirect(
        url_for(
            'session_details',
            session_id=session_id
        )
    )


# --------------------------------------------------
# SESSION REPORT
# --------------------------------------------------

@app.route('/session-report/<int:session_id>')
def session_report(session_id):

    workshop_session = Session.query.get_or_404(
        session_id
    )

    participants = Participant.query.filter_by(
        event_id=workshop_session.event_id
    ).all()

    total = len(participants)

    attendance_records = SessionAttendance.query.filter_by(
        session_id=session_id,
        attended=True
    ).all()

    present = len(attendance_records)

    not_marked = total - present

    percentage = (
        (present / total) * 100
        if total > 0
        else 0
    )

    return render_template(
        'session_report.html',
        session=workshop_session,
        total=total,
        present=present,
        not_marked=not_marked,
        percentage=round(percentage, 2)
    )


# --------------------------------------------------
# AUDIT LOGS
# --------------------------------------------------

@app.route('/audit-logs')
def audit_logs():

    logs = AuditLog.query.order_by(
        AuditLog.timestamp.desc()
    ).all()

    return render_template(
        'audit_logs.html',
        logs=logs
    )


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route('/health')
def health():

    return jsonify({
        'status': 'success',
        'message': 'EventSync application is running'
    })


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == '__main__':

    app.run(
        debug=True
    )