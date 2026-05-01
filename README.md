# Videoflix Backend

![Videoflix Logo](img/logo.png)

Videoflix is a video streaming platform backend built with **Django** and **Django REST Framework**. It serves as a Netflix-clone backend, handling secure user authentication via HTTP-Only cookies, video management, and adaptive bitrate streaming (HLS) using **FFmpeg** and **Redis**.

## Features

* **User Authentication**: Custom implementation using JWT stored in HTTP-Only Cookies (Access & Refresh tokens).
* **Account Management**: Registration with email activation, login/logout, and password reset workflows.
* **Video Streaming**: Supports **HLS (HTTP Live Streaming)** delivery.
* **Background Processing**: Asynchronous video transcoding into multiple resolutions (480p, 720p, 1080p) using **Django-RQ** and **Redis**.
* **Containerization**: Fully Dockerized environment (Django, PostgreSQL, Redis).

## Tech Stack

* **Framework**: Django 5.2, Django REST Framework
* **Database**: PostgreSQL 15+
* **Asynchronous Tasks**: Redis & Django-RQ
* **Video Processing**: FFmpeg
* **Containerization**: Docker & Docker Compose
* **Dependency Management**: Poetry (via pyproject.toml and poetry.lock)
* **Tool Versioning**: mise (via mise.toml)

## Installation & Setup

### Prerequisites

* Docker & Docker Compose installed.
* mise and Poetry installed (optional)

### 1. Clone the repository
```bash
git clone https://github.com/GiovanniWitulski/Videoflix.git
cd videoflix
```
### 2. Environment Configuration
Create a .env file in the root directory based on the template:

```bash
cp .env.template .env
```

Open .env and configure your settings (Postgres credentials, Email settings, etc.):

```bash
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_PASSWORD=adminpassword
DJANGO_SUPERUSER_EMAIL=admin@example.com

SECRET_KEY="django-insecure-<your_secret_key_here>"
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
FRONTEND_URL=<your_frontend_url_here>

DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=db
DB_PORT=5432

REDIS_HOST=redis
REDIS_LOCATION=redis://redis:6379/1
REDIS_PORT=6379
REDIS_DB=0

EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=your_email_user
EMAIL_HOST_PASSWORD=your_email_user_password
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
DEFAULT_FROM_EMAIL=default_from_email
```

### 3. Run the Application

### Option A: Build and Run with Docker (Recommended)
The project includes a docker-compose.yml to orchestrate the Backend, Database, and Redis services.

```bash
docker-compose up -d --build
```

Note: The backend.entrypoint.sh script automatically runs migrations and creates a superuser if defined in the environment variables.


### Option B: Local Development Setup (with mise & Poetry)
If you prefer to run the Django server locally for development without the backend container.
1. Install Tooling Versions: Run mise install to ensure the correct Python version is set up based on the mise.toml.
2. Install Dependencies: Run poetry install to install all project packages defined in pyproject.toml.
3. Activate Environment: Enter the virtual environment with poetry shell.
4. Run Server: Apply migrations (python manage.py migrate) and start the server (python manage.py runserver).

(Note: Even when running the backend locally, you will still need local or Dockerized instances of PostgreSQL and Redis to fully run the application).
## API Documentation

The API uses **HTTP-Only Cookies** for authentication. The frontend does not need to handle tokens manually in headers, as they are automatically managed by the browser.

### Authentication

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/register/` | Register a new user. Sends an activation email. | ❌ |
| `POST` | `/api/login/` | Authenticate user. Sets `access_token` and `refresh_token` cookies. | ❌ |
| `POST` | `/api/logout/` | Blacklists refresh token and clears cookies. | ✅ |
| `POST` | `/api/token/refresh/` | Refreshes the access token using the http-only refresh cookie. | ✅ |
| `GET` | `/api/activate/<uidb64>/<token>/` | Activates a user account via email link. | ❌ |
| `POST` | `/api/password_reset/` | Sends a password reset link to the user's email. | ❌ |
| `POST` | `/api/password_confirm/...` | Resets the password using the token from the email. | ❌ |

### Video Streaming

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/video/` | List all available videos with metadata. | ✅ |
| `GET` | `/api/video/<id>/<res>/index.m3u8` | Fetch HLS master playlist for a specific resolution. | ✅ |
| `GET` | `/api/video/<id>/<res>/<seg>/` | Fetch specific video segment (`.ts` file). | ✅ |

## Video Transcoding Workflow

When a video is uploaded via the Django Admin panel:
* A `post_save` signal is triggered.
* A task is enqueued in **Redis** via **django-rq**.
* A background worker picks up the task and uses **FFmpeg** to convert the video into HLS format (`.m3u8` playlists and `.ts` segments) for 480p, 720p, and 1080p resolutions.

