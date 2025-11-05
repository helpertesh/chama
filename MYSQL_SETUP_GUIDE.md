# MySQL Database Setup Guide

## 🎯 Overview
This guide will help you connect your Django Chama Management System to a MySQL database instead of SQLite.

---

## 📋 Prerequisites

### 1. **Have MySQL Installed**
- **Windows**: Download from https://dev.mysql.com/downloads/installer/
- **Linux**: `sudo apt-get install mysql-server`
- **Mac**: `brew install mysql`

### 2. **Create MySQL Database**
Open MySQL command line or any MySQL client and run:

```sql
CREATE DATABASE chama_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## 🔧 Step-by-Step Setup

### Step 1: Install MySQL Driver

Open terminal in your project folder and run:

```bash
pip install mysqlclient
```

**⚠️ Windows Users**: If you get errors, you may need to install:
- Microsoft C++ Build Tools
- Or use `pip install pymysql` instead (see alternative below)

**Alternative for Windows** (easier):
```bash
pip install pymysql
```

If using PyMySQL, add this to `chama_backend/__init__.py`:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Step 2: Configure Settings

I've already updated `chama_backend/settings.py` for you! Now you need to update these values:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'chama_db',           # ← Your database name
        'USER': 'root',                # ← Your MySQL username
        'PASSWORD': 'yourpassword',    # ← Your MySQL password
        'HOST': 'localhost',           # ← Database location
        'PORT': '3306',                # ← MySQL port (usually 3306)
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
        },
    }
}
```

### Step 3: Update Credentials in settings.py

**Open** `chama_backend/settings.py` and **find** the `DATABASES` section (around line 81).

**Replace** these values with YOUR MySQL credentials:
- `'NAME'`: Your database name (e.g., 'chama_db')
- `'USER'`: Your MySQL username (usually 'root')
- `'PASSWORD'`: Your MySQL password
- `'HOST'`: 'localhost' for local database, or IP address for remote

### Step 4: Create Database Tables

After configuring settings, run these commands:

```bash
# Create migration files (if not already created)
python manage.py makemigrations

# Apply migrations to MySQL database
python manage.py migrate
```

This will create all your tables in MySQL!

### Step 5: Create Superuser

```bash
python manage.py createsuperuser
```

---

## 🌐 Connecting to Remote/External MySQL

If your MySQL database is on another server:

1. **Update HOST** in settings.py:
   ```python
   'HOST': 'your-server-ip-or-domain.com',  # External server
   ```

2. **Update PORT** if different:
   ```python
   'PORT': '3306',  # Usually 3306, but check with your hosting
   ```

3. **Allow Remote Access** in MySQL:
   ```sql
   CREATE USER 'your_username'@'%' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON chama_db.* TO 'your_username'@'%';
   FLUSH PRIVILEGES;
   ```

4. **Configure MySQL Server** to allow remote connections:
   - Edit MySQL config file: `/etc/mysql/mysql.conf.d/mysqld.cnf`
   - Change `bind-address = 127.0.0.1` to `bind-address = 0.0.0.0`
   - Restart MySQL: `sudo systemctl restart mysql`

5. **Firewall**: Make sure port 3306 is open

---

## 🔍 Testing Connection

Test your connection:

```bash
python manage.py dbshell
```

If it works, you'll see MySQL prompt! Type `exit` to leave.

---

## ⚠️ Common Issues & Solutions

### Issue 1: "ModuleNotFoundError: No module named 'MySQLdb'"

**Solution**: Install mysqlclient or use PyMySQL
```bash
pip install mysqlclient
# OR for Windows
pip install pymysql
```

### Issue 2: "Access denied for user"

**Solution**: Check username/password in settings.py

### Issue 3: "Can't connect to MySQL server"

**Solutions**:
- Check if MySQL is running: `mysql -u root -p`
- Verify HOST and PORT are correct
- For remote: check firewall and MySQL remote access settings
- Test connection: `mysql -h your_host -u username -p`

### Issue 4: "Unknown database 'chama_db'"

**Solution**: Create the database first:
```sql
CREATE DATABASE chama_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Issue 5: "Packages have conflicting dependencies"

**Solution for Windows**:
```bash
# Install these first
pip install wheel
pip install pipwin

# Then install
pipwin install mysqlclient
```

---

## 🔐 Security Best Practices

### 1. **Don't Hardcode Passwords**

**Bad** (Don't do this!):
```python
'PASSWORD': 'mypassword123',
```

**Good** (Use environment variables):
```python
import os

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'chama_db'),
        'USER': os.environ.get('DB_USER', 'root'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
    }
}
```

### 2. **Use .env File**

Create `.env` file in project root:
```
DB_NAME=chama_db
DB_USER=your_username
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=3306
```

Install python-decouple:
```bash
pip install python-decouple
```

Update settings.py:
```python
from decouple import config

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT'),
    }
}
```

**⚠️ IMPORTANT**: Add `.env` to `.gitignore`!

---

## 📊 Switching Back to SQLite

If you want to use SQLite again for development:

1. **Comment out** MySQL configuration in `settings.py`
2. **Uncomment** SQLite section:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

3. Run migrations:
```bash
python manage.py migrate
```

---

## ✅ Checklist

- [ ] MySQL installed and running
- [ ] Database created
- [ ] mysqlclient or PyMySQL installed
- [ ] settings.py updated with credentials
- [ ] Migrations run successfully
- [ ] Superuser created
- [ ] Can connect with `python manage.py dbshell`

---

## 🎉 You're Done!

Your Django app is now connected to MySQL!

**Next Steps**:
1. Start server: `python manage.py runserver`
2. Create superuser (if not done): `python manage.py createsuperuser`
3. Visit admin panel: http://127.0.0.1:8000/admin

---

## 📚 Additional Resources

- [Django MySQL Documentation](https://docs.djangoproject.com/en/stable/ref/databases/#mysql-notes)
- [MySQL Official Docs](https://dev.mysql.com/doc/)
- [PyMySQL Documentation](https://pymysql.readthedocs.io/)

---

**Need Help?**
- Check error messages carefully
- Google the specific error
- Ask on Stack Overflow

Good luck! 🚀





