# CourseHUB (auth, courses, batches, enrollment)

After updating: pip install -r requirements.txt, python manage.py migrate,
python manage.py seed_courses

## 1. MySQL (run in the MySQL shell)
    CREATE DATABASE coursehub CHARACTER SET utf8mb4;
    CREATE USER 'coursehub'@'localhost' IDENTIFIED BY 'choose-a-password';
    GRANT ALL PRIVILEGES ON coursehub.* TO 'coursehub'@'localhost';
    GRANT ALL PRIVILEGES ON test_coursehub.* TO 'coursehub'@'localhost';

## 2. Backend
    cd backend
    python -m venv .venv
    .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # macOS/Linux: cp, then edit the values
    python manage.py migrate
    python manage.py createsuperuser   # this is the Admin account
    python manage.py test accounts
    python manage.py runserver

No MySQL yet? Set DB_ENGINE=sqlite in .env.
API docs: http://localhost:8000/api/docs/

## 3. Frontend (second terminal, Node 18+)
    cd frontend
    npm install
    npm run dev                   # http://localhost:5173

## How they talk
Vite forwards /api to Django, so the browser sees one origin.
The access token stays in memory. The refresh token is an HttpOnly cookie,
protected by CSRF, rotated on use and blacklisted on logout.

## Testing with Postman or Swagger
Call GET /api/v1/auth/csrf/ first, then send the csrftoken cookie value
as the X-CSRFToken header on login, refresh and logout.

## Roles
Registration always creates a Student. To create a Trainer, add a user at
/admin/ and set the role to Trainer.
