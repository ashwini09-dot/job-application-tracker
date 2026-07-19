# Job Application Tracker API

A RESTful backend application built with **FastAPI** and **MongoDB** to help users manage their job applications efficiently. The application provides secure authentication, tracks the complete job application lifecycle using a state machine, manages resumes with GridFS, and supports session-based JWT authentication.

---

## Features

### Authentication

* User signup
* Email verification using OTP
* Secure login with JWT authentication
* Encrypted Access Token and Refresh Token
* Multi-device session management
* Logout
* Refresh Access Token

---

### Job Application Management

* Create a new job application
* Get a single application
* Get all applications of the logged-in user
* Update application details
* Delete an application

---

### Job Status Workflow (State Machine)

Supported application flow:

```
Applied
    ↓
Screening
    ↓
Interview
    ↓
Offer
   ↙     ↘
Accepted  Rejected
```

Invalid transitions are automatically rejected.

Each status change is stored in the application's status history.

---

### Resume Management

* Upload resume (PDF/DOC/DOCX)
* Store resumes using MongoDB GridFS
* Download uploaded resume

---

### Statistics

View application statistics for the logged-in user.

Example:

* Total Applications
* Applied
* Screening
* Interview
* Offer
* Accepted
* Rejected

---

## Tech Stack

* Python 3.12+
* FastAPI
* MongoDB
* Motor (Async MongoDB Driver)
* GridFS
* JWT
* Cryptography (Fernet Encryption)
* Passlib (Bcrypt)
* Pydantic v2
* Uvicorn

---

## Project Structure

```
job_application_tracker/
│
├── main.py                 # FastAPI routes
├── auth_service.py         # Business logic
├── security.py             # JWT & authentication
├── database.py             # MongoDB connection
├── config.py               # Environment settings
├── schemas.py              # Pydantic models
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/<your-username>/job_application_tracker.git

cd job_application_tracker
```

---

### Create Virtual Environment

```bash
python -m venv .venv
```

Activate it

Windows

```bash
.venv\Scripts\activate
```

Linux/Mac

```bash
source .venv/bin/activate
```

---

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Configure Environment Variables

Create a `.env` file.

Example:

```env
MONGO_URL=mongodb://localhost:27017

DB_NAME=job_application_tracker

JWT_SECRET_KEY=your_secret_key

JWT_ALGORITHM=HS256

JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

REFRESH_TOKEN_EXPIRE_DAYS=7

TOKEN_EXPIRATION_KEY=your_fernet_key

MAX_SESSIONS_PER_USER=5
```

---

### Run the Server

```bash
uvicorn job_application_tracker.main:app --reload
```

---

## API Documentation

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

## API Endpoints

### Authentication

| Method | Endpoint              | Description          |
| ------ | --------------------- | -------------------- |
| POST   | `/auth/signup`        | Register a new user  |
| POST   | `/auth/generate-otp`  | Generate OTP         |
| POST   | `/auth/verify-email`  | Verify email         |
| POST   | `/auth/login`         | Login                |
| POST   | `/auth/refresh-token` | Refresh access token |
| POST   | `/auth/logout`        | Logout               |

---

### Job Applications

| Method | Endpoint                            |
| ------ | ----------------------------------- |
| POST   | `/job_application/add`              |
| GET    | `/job_application/`                 |
| GET    | `/job_application/{id}`             |
| PATCH  | `/job_application/app`              |
| PATCH  | `/job_application/` (Status Update) |
| DELETE | `/job_application/`                 |
| GET    | `/job_application/statistics`       |

---

### Resume

| Method | Endpoint                           |
| ------ | ---------------------------------- |
| POST   | `/job_application/{job_id}/resume` |
| GET    | `/job_application/{job_id}/resume` |

---

## Security

* Passwords are hashed using Bcrypt.
* JWT tokens are encrypted using Fernet.
* Protected endpoints require Bearer Authentication.
* Users can only access their own job applications.
* Refresh Tokens are stored securely with hashed values.

---

## Future Enhancements

* Resume parsing
* Email notifications
* Company dashboard
* Search and filtering
* Pagination
* Interview scheduling
* Notes and reminders
* Application deadline tracking
* Docker Compose support
* CI/CD pipeline
* Unit and Integration Tests

---

## Author

**Ashwini Bandi**

Biomedical Engineer | FastAPI Backend Developer | Python Developer

---
