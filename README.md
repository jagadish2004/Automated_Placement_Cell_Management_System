# Automated Placement Cell Management System

Full-stack starter project:
- Backend: Python, Django, Django REST Framework, JWT
- Frontend: React + Vite
- Database: MySQL (SQLite fallback for quick local testing)

## Features
- Student registration/login and profile management
- Company and job management (staff/admin)
- Students can browse jobs and apply with an optional resume
- Admins can review applications and update status
- Django admin panel
- REST API with JWT authentication

## 1. Backend setup (Windows PowerShell)

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

For MySQL, create a database:
```sql
CREATE DATABASE placement_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
Edit `backend/.env` with your MySQL username/password and set `DB_ENGINE=mysql`.
If you want to test immediately without configuring MySQL, leave `DB_ENGINE=sqlite`.

Then run:
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend: http://127.0.0.1:8000
Admin panel: http://127.0.0.1:8000/admin/

## 2. Frontend setup

Open another terminal:
```powershell
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:5173

## 3. First use
1. Register a student account in the frontend.
2. Log in.
3. Ask an admin to create companies and jobs using Django Admin at `/admin/`.
4. Students can view jobs and apply.
5. Admin users can review applications in Django Admin or use the API.

Create an admin account with `createsuperuser`. Staff users can access management APIs.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Register student |
| POST | `/api/auth/token/` | Obtain JWT token |
| POST | `/api/auth/token/refresh/` | Refresh JWT |
| GET/PATCH | `/api/profile/` | Current student profile |
| GET | `/api/companies/` | List companies |
| POST | `/api/companies/` | Create company (staff) |
| GET | `/api/jobs/` | List active jobs |
| POST | `/api/jobs/` | Create job (staff) |
| GET/POST | `/api/applications/` | List/apply |
| PATCH | `/api/applications/<id>/status/` | Update status (staff) |

## Important notes
- This is a functional educational starter project, not a production deployment.
- Change `SECRET_KEY`, configure `ALLOWED_HOSTS`, HTTPS, email, file storage and stronger validation before deployment.
- Resume uploads are stored in `backend/media/resumes/`.
- The AI resume screening feature is intentionally not enabled in this first version; build and verify the core workflow before adding an ML model.
