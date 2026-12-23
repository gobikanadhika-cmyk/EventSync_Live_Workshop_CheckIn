# EventSync – Live Workshop Check-In System

## Project Overview
EventSync is a web-based workshop and event attendance management system developed using Python and Flask.

It helps organizers manage workshop events, register participants, track attendance, and generate attendance reports.

## Features

- Event creation and management
- Participant registration
- Seat capacity validation
- QR code generation for participants
- Camera-based QR code scanning
- QR-based participant check-in
- Duplicate check-in prevention
- Participant check-in and check-out
- Workshop session management
- Session-wise attendance tracking
- Attendance dashboard
- Audit history
- Attendance report generation
- CSV report download

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- JavaScript
- Flask-SocketIO
- QR Code
- HTML5 QR Code Scanner

## Project Structure

```text
EventSync_Live_Workshop_CheckIn/
├── data/
├── models/
├── reports/
├── static/
│   ├── css/
│   ├── js/
│   └── qr_codes/
├── templates/
├── app.py
├── config.py
├── database.py
├── models.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd EventSync_Live_Workshop_CheckIn
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## Database

SQLite is used to store event details, participant information, attendance records, workshop sessions, and audit logs.

## QR Code Check-In

Each registered participant receives a unique QR code. The browser-based scanner reads the QR code and sends the participant code to the Flask application for verification and check-in.

## Project Status

Core event management, participant registration, QR scanning, attendance tracking, session reports, and CSV export have been tested.

## Developed By

M.B. Gobika

B.Sc. Computer Science (AI & DS)