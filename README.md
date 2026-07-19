# Job Application Tracker API

A RESTful backend application built with **FastAPI** to help users manage and track their job applications throughout the hiring process.

## Features

* User authentication with JWT
* User signup and login
* Secure password hashing
* Session management
* Create job applications
* View all job applications
* Update job application details
* Track application status
* Dockerized application for easy deployment
* MongoDB database integration

## Tech Stack

* **Backend:** FastAPI
* **Database:** MongoDB
* **Authentication:** JWT (JSON Web Tokens)
* **Password Hashing:** Passlib (bcrypt)
* **Validation:** Pydantic
* **Containerization:** Docker
* **Language:** Python 3.12

## Project Structure

```text
job_application_tracker/
│── auth_service.py
│── config.py
│── database.py
│── main.py
│── schemas.py
│── security.py
│── requirements.txt
│── Dockerfile
│── .dockerignore
│── .gitignore
```

## Installation

### Clone the repository

```bash
git clone https://github.com/ashwini09-dot/job-application-tracker.git
cd job-application-tracker
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment

**Windows**

```bash
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Configure MongoDB

Ensure MongoDB is running locally.

Default configuration:

```python
MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "job_appl_db"
```

## Run the application

```bash
uvicorn main:app --reload
```

The API will be available at:

```
http://127.0.0.1:8000
```

## API Documentation

Swagger UI:

```
http://127.0.0.1:8000/docs
```

ReDoc:

```
http://127.0.0.1:8000/redoc
```

## Docker

### Build the Docker image

```bash
docker build -t job_application_tracker:v1 .
```

### Run the Docker container

```bash
docker run -p 8000:8000 job_application_tracker:v1
```

## Future Enhancements

* Resume upload support
* Email notifications
* Application statistics dashboard
* Search and filtering
* Interview scheduling
* Role-based access control
* Pagination
* Docker Compose support
* CI/CD pipeline
* Unit and integration testing

## Author

**Ashwini Bandi**

Biomedical Engineer | Backend Developer | FastAPI Enthusiast

GitHub: https://github.com/ashwini09-dot
