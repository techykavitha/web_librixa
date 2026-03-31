# 📚 LIBRIXA – Library Management System

Converted from localStorage → Flask + SQLite real backend database.

## Run Locally
```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

## Default Logins
- **Admin**: ID `admin` / Password `admin123`
- **Student**: Reg No `24BCE1739` / Password `student123`

## Deploy to Render.com (Free Global Link)
1. Push to GitHub
2. render.com → New → Web Service → connect repo
3. Build: `pip install -r requirements.txt`
4. Start: `gunicorn app:app`
5. Get your free link: https://librixa.onrender.com
