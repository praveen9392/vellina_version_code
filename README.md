# Narendra Software Solutions API

A production-grade, role-based Software Company Management API built with FastAPI, SQLAlchemy, and PostgreSQL.

## Features

- **Role-Based Access Control (RBAC)**: Supports `Admin`, `Employee`, and `Client` roles.
- **JWT Authentication**: Secure login and token-based authorization.
- **Database Management**: Integrated with PostgreSQL using SQLAlchemy ORM.
- **Service Request Flow**: Clients can raise requests, admins can approve/reject, and projects are auto-created upon approval.
- **Messaging System**: Intra-system messaging for project collaboration.
- **Automated Seeding**: Root admin user is seeded on first boot.

## Tech Stack

- **Backend**: Python 3.10+, FastAPI
- **Database**: PostgreSQL, SQLAlchemy
- **Authentication**: JWT (python-jose), Passlib (bcrypt)
- **Deployment**: Configured for Render

---

## Getting Started

### 1. Prerequisites
- Python 3.10 or higher
- PostgreSQL database (running locally or on Render)

### 2. Environment Setup
Create a `.env` file in the root directory (use `.env.example` as a template):

```env
PROJECT_NAME="Narendra Software Solutions API"
DATABASE_URL=postgresql://user:password@localhost:5432/narendra_db
SECRET_KEY=your_secret_key_here
ADMIN_EMAIL=admin@narendra.com
ADMIN_PASSWORD=Admin@123
```

### 3. Installation
Activate your virtual environment and install dependencies:

```powershell
# Windows
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Database Initialization
Run the initialization script to create tables and seed the admin user:

```powershell
set PYTHONPATH=.
python -m app.db.init_db
```

### 5. Running the API
Start the FastAPI server using Uvicorn:

```powershell
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Visit `http://127.0.0.1:8000/docs` for the interactive Swagger documentation.

---

## API Functionalities

### Authentication
- `POST /auth/login`: Exchange credentials for a JWT access token.
- `GET /auth/me`: Get current user profile.

### Admin
- `POST /admin/employees`: Create and manage employee accounts.
- `POST /admin/clients`: Register client users.
- `POST /admin/companies`: Onboard new client companies.
- `POST /admin/services`: Define service offerings.
- `POST /admin/projects`: Manually create or manage projects.

### Client
- `POST /client/service-request`: Raise a request for a specific service.
- `GET /client/projects`: View status of own projects.
- `POST /client/messages`: Communicate with the team.

### Employee
- `GET /employee/projects`: View assigned projects.
- `PUT /employee/projects/{id}/status`: Update project progress.

---

## Testing the API
Refer to the [API Test Data Guide](api_test_data.md) for sample payloads and testing sequences.
