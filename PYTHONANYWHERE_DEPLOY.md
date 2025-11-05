# 🐍 PythonAnywhere Deployment Guide

Complete guide to deploy your Chama app on PythonAnywhere (FREE tier available!)

---

## 📦 What to Zip and Upload

### ✅ INCLUDE These Files/Folders:

```
chama/
├── accounts/              ✅ Your app
├── chamas/                ✅ Your app
├── training/              ✅ Your app
├── chama_backend/         ✅ Django project settings
├── templates/             ✅ HTML templates
├── static/                ✅ Static files (CSS, JS, images)
├── media/                 ✅ User uploads (optional - can be large)
├── manage.py              ✅ Django management
├── requirements.txt       ✅ Dependencies
├── Procfile               ✅ (if exists)
└── README.md              ✅ Documentation
```

### ❌ EXCLUDE These (Don't Zip):

```
❌ venv/                   (Virtual environment - too large)
❌ __pycache__/            (Python cache - auto-generated)
❌ .git/                   (Git repository - not needed)
❌ db.sqlite3              (Local database - use MySQL instead)
❌ .env                    (Secrets - add manually on PythonAnywhere)
❌ staticfiles/            (Will be generated)
❌ *.pyc                   (Compiled Python files)
❌ check_mysql.py          (Local testing scripts)
❌ check_table_data.py     (Local testing scripts)
```

---

## 🚀 Step-by-Step Deployment

### Step 1: Prepare Your Project

1. **Clean up unnecessary files:**
   ```bash
   # Remove Python cache
   Get-ChildItem -Path . -Include __pycache__,*.pyc -Recurse -Force | Remove-Item -Force -Recurse
   ```

2. **Create a clean zip file:**
   - Select these folders/files:
     - `accounts/`
     - `chamas/`
     - `training/`
     - `chama_backend/`
     - `templates/`
     - `static/`
     - `media/` (optional, can be large)
     - `manage.py`
     - `requirements.txt`
     - `Procfile` (if exists)
     - `README.md`
   
   - Right-click → "Send to" → "Compressed (zipped) folder"
   - Name it: `chama-app.zip`

### Step 2: Sign Up for PythonAnywhere

1. Go to https://www.pythonanywhere.com
2. Click **"Beginner"** (Free tier)
3. Sign up with email or GitHub
4. Verify your email

### Step 3: Upload Your Project

1. **Open the Files tab** in PythonAnywhere dashboard
2. Navigate to `/home/yourusername/`
3. Click **"Upload a file"**
4. Upload `chama-app.zip`
5. **Extract the zip:**
   - Click on `chama-app.zip`
   - Click **"Extract"**
   - This creates a `chama-app/` folder

### Step 4: Set Up Virtual Environment

1. **Open the Consoles tab**
2. Click **"Bash"** to open a console
3. Navigate to your project:
   ```bash
   cd chama-app
   ```
4. Create virtual environment:
   ```bash
   python3.10 -m venv venv
   # Or use: python3.9 -m venv venv
   ```
5. Activate it:
   ```bash
   source venv/bin/activate
   ```
6. Install dependencies:
   ```bash
   pip install --user -r requirements.txt
   ```
   Note: On free tier, use `--user` flag

### Step 5: Configure Database

PythonAnywhere free tier includes MySQL!

1. **Open the Databases tab**
2. Click **"Initialize MySQL"** (if first time)
3. **Create your database:**
   ```sql
   CREATE DATABASE chama_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
4. **Note your credentials:**
   - Username: `yourusername`
   - Database: `chama_db`
   - Host: `yourusername.mysql.pythonanywhere-services.com`
   - Password: (you set this during MySQL initialization)

### Step 6: Configure Environment Variables

1. **In the Files tab**, create `.env` file in your project folder:
   ```
   USE_MYSQL=1
   DB_NAME=chama_db
   DB_USER=yourusername
   DB_PASSWORD=your_mysql_password
   DB_HOST=yourusername.mysql.pythonanywhere-services.com
   DB_PORT=3306
   SECRET_KEY=your-secret-key-here
   DEBUG=False
   ALLOWED_HOSTS=yourusername.pythonanywhere.com
   ```

2. **Generate secret key** (run locally):
   ```bash
   python generate_secret_key.py
   ```

### Step 7: Run Migrations

In the Bash console:
```bash
cd ~/chama-app
source venv/bin/activate
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### Step 8: Create Web App

1. **Open the Web tab**
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"**
4. Select **Python 3.10** (or 3.9)
5. Click **"Next"**

### Step 9: Configure WSGI File

1. Click the **WSGI configuration file** link
2. **Delete all content** and replace with:
   ```python
   import os
   import sys

   # Add your project directory to the path
   path = '/home/yourusername/chama-app'
   if path not in sys.path:
       sys.path.insert(0, path)

   # Set environment variables
   os.environ['DJANGO_SETTINGS_MODULE'] = 'chama_backend.settings'

   # Activate virtual environment
   activate_this = '/home/yourusername/chama-app/venv/bin/activate_this.py'
   if os.path.exists(activate_this):
       with open(activate_this) as f:
           code = compile(f.read(), activate_this, 'exec')
           exec(code, dict(__file__=activate_this))

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

3. **Replace `yourusername`** with your actual PythonAnywhere username
4. Click **"Save"**

### Step 10: Configure Static Files

1. **In the Web tab**, scroll to **"Static files"**
2. Add mappings:
   - **URL:** `/static/`
   - **Directory:** `/home/yourusername/chama-app/staticfiles`
   
   - **URL:** `/media/`
   - **Directory:** `/home/yourusername/chama-app/media`

### Step 11: Reload Web App

1. Click the green **"Reload"** button
2. Your app should be live at: `https://yourusername.pythonanywhere.com`

---

## 📋 Quick Checklist

- [ ] Zipped project (excluding venv, __pycache__, .git)
- [ ] Uploaded and extracted on PythonAnywhere
- [ ] Created virtual environment
- [ ] Installed requirements
- [ ] Created MySQL database
- [ ] Configured .env file
- [ ] Ran migrations
- [ ] Created superuser
- [ ] Collected static files
- [ ] Configured WSGI file
- [ ] Set up static file mappings
- [ ] Reloaded web app

---

## 🎯 What to Zip (Summary)

**✅ ZIP THIS:**
- All your app folders (`accounts/`, `chamas/`, `training/`)
- `chama_backend/` folder
- `templates/` folder
- `static/` folder
- `media/` folder (optional)
- `manage.py`
- `requirements.txt`

**❌ DON'T ZIP:**
- `venv/` (virtual environment)
- `__pycache__/` folders
- `.git/` folder
- `.env` file (add manually)
- `db.sqlite3`
- `staticfiles/` folder

---

## 🆘 Troubleshooting

### Issue: "Module not found"
- Make sure you activated venv before installing
- Use `pip install --user -r requirements.txt` on free tier

### Issue: Static files not loading
- Run `python manage.py collectstatic`
- Check static file mappings in Web tab

### Issue: Database connection error
- Verify MySQL credentials in .env
- Check database exists: `SHOW DATABASES;`

### Issue: 500 Internal Server Error
- Check error log in Web tab
- Verify DEBUG=False and ALLOWED_HOSTS set correctly

---

## 💡 Tips

1. **Free tier limitations:**
   - Custom domain requires paid plan
   - App may sleep after inactivity
   - Limited CPU time

2. **File size limits:**
   - Free tier: 512MB disk space
   - Don't upload large media files

3. **MySQL on PythonAnywhere:**
   - Free tier includes MySQL
   - Database name: `yourusername$chama_db`
   - Use your username as prefix

---

## 🎉 You're Done!

Your app should be live at: `https://yourusername.pythonanywhere.com`

**Need help?** Check the error logs in the Web tab!


