# VolunteerConnect – Live Shift Planner

## Project Overview

VolunteerConnect is a Django-based web application designed to manage volunteer activities, events, and shift scheduling.

It helps organizers create events and shifts, while volunteers can explore opportunities, register for shifts, and manage their participation.

The system also supports attendance tracking and activity history.

## Technologies Used

- Python
- Django
- HTML
- CSS
- JavaScript
- SQLite
- Django Authentication System

## Main Features

### 1. User Registration and Login
- User registration and authentication.
- Separate roles for Volunteers, Organizers, Zone Leads, and Administrators.
- Role-based dashboard access.

### 2. Event Management
- Organizers can create and manage events.
- Event details include title, description, location, start date, and end date.

### 3. Shift Management
- Organizers can create and edit shifts.
- Each shift includes start time, end time, capacity, and zone.
- Shift time validation prevents invalid time ranges.

### 4. Volunteer Registration
- Volunteers can view available events and shifts.
- Volunteers can sign up for shifts.
- Volunteers can withdraw from registered shifts.
- Duplicate registrations are prevented.

### 5. Scheduling Validation
- Prevents volunteers from registering for overlapping active shifts.
- Checks shift capacity before accepting registrations.
- Uses database transactions and row locking in the signup workflow.

### 6. Attendance Management
- Organizers can mark volunteers as Present or Absent.
- Attendance records are maintained in the database.

### 7. Activity History
- Organizers can view activity records.
- Audit logs track relevant actions and attendance updates.

### 8. Dashboard Refresh
- Users can manually refresh the dashboard to view updated information.

## Project Structure

```text
VolunteerConnect/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── volunteers/
│   ├── migrations/
│   ├── templates/
│   │   └── volunteers/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── tests.py
│   └── ...
│
├── venv/
├── db.sqlite3
├── backup.json
├── manage.py
└── README.md
```

## Installation and Setup

### 1. Clone or download the project

Open the project folder in VS Code.

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install Django

```powershell
python -m pip install django
```

### 4. Apply database migrations

```powershell
python manage.py migrate
```

### 5. Start the development server

```powershell
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## Automated Testing

Run the automated test suite using:

```powershell
python manage.py test volunteers
```

**Current test result:** 15 tests passed successfully.

The tests cover model creation, role profiles, event and shift records, signup status, duplicate signup prevention, attendance, and audit logs.

## Database Backup

To create a backup of the project data:

```powershell
python manage.py dumpdata --indent 2 > backup.json
```

## Future Enhancements

- Real-time dashboard updates using WebSockets or Server-Sent Events.
- Improved concurrency handling with a production database such as PostgreSQL.
- Advanced reports and volunteer participation analytics.
- Enhanced Zone Lead and Administrator workflows.
- Email notifications for event and shift updates.

## Conclusion

VolunteerConnect provides a centralized platform for managing volunteer events, shift scheduling, registrations, and attendance.

The application aims to simplify volunteer coordination and improve the management of community activities.