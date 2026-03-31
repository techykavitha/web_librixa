# ✅ HOW TO RUN LIBRIXA (MySQL Version)

Data is now stored permanently in **MySQL** — it will never be lost on restart.

---

## 🛢️ STEP 1 — Set Up MySQL

### Option A — MySQL already installed on your PC
1. Open **MySQL Workbench** or any MySQL client
2. Run this command to create the database:
   ```sql
   CREATE DATABASE librixa CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Note down your MySQL **username**, **password**, **host** (usually `localhost`), and **port** (usually `3306`)

### Option B — Install MySQL (if not installed)
Download from: https://dev.mysql.com/downloads/installer/
- During setup, set a **root password** — remember it!
- After install, open MySQL Command Line and run the CREATE DATABASE command above.

---

## 🐍 STEP 2 — Install Python

Download from: https://python.org/downloads  
⚠️ During install, CHECK the box **"Add Python to PATH"**

---

## 📂 STEP 3 — Open Command Prompt in the librixa folder

- Extract the zip to your Desktop
- Open the `librixa` folder
- Click the address bar at the top → type `cmd` → press Enter

---

## ⚙️ STEP 4 — Configure Your MySQL Details

Edit app.py and update these lines near the top with your actual MySQL credentials:

```python
MYSQL_USER     = os.environ.get('MYSQL_USER',     'root')       # your MySQL username
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')   # your MySQL password
MYSQL_HOST     = os.environ.get('MYSQL_HOST',     'localhost')  # usually localhost
MYSQL_PORT     = os.environ.get('MYSQL_PORT',     '3306')       # usually 3306
MYSQL_DB       = os.environ.get('MYSQL_DB',       'librixa')    # database name you created
```

---

## 📦 STEP 5 — Install Dependencies (only once)

```
pip install flask flask-sqlalchemy werkzeug gunicorn PyMySQL cryptography
```

---

## ▶️ STEP 6 — Start the Server

```
python app.py
```

Open in browser: http://localhost:5000

The app will automatically create all tables in your MySQL database on first run!

---

## 🔐 Default Logins

| Role    | ID / Reg No | Password          |
|---------|-------------|-------------------|
| Admin   | admin       | Librixa@Admin2024 |
| Student | 24BCE1739   | Librixa@2024      |

---

## To stop the server
Press Ctrl + C in the Command Prompt
