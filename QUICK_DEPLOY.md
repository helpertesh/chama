# ⚡ Quick Deployment Guide

## 🚀 Fastest Way to Deploy (Render.com - 10 minutes)

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Ready for deployment"
git remote add origin https://github.com/YOUR_USERNAME/chama-app.git
git push -u origin main
```

### Step 2: Deploy on Render

1. Go to https://render.com → Sign up with GitHub
2. Click **"New +"** → **"PostgreSQL"**
   - Name: `chama-db`
   - Click **"Create Database"**
   - **Copy the Internal Database URL**

3. Click **"New +"** → **"Web Service"**
   - Connect your GitHub repo
   - Settings:
     - **Name:** `chama-app`
     - **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
     - **Start Command:** `gunicorn chama_backend.wsgi:application`

4. Add Environment Variables:
   ```
   SECRET_KEY=your-secret-key-here
   DEBUG=False
   ALLOWED_HOSTS=chama-app.onrender.com
   DATABASE_URL=paste-your-postgres-url-here
   ```

5. Click **"Create Web Service"**

6. After deployment, run migrations:
   - Go to **Shell** tab in Render dashboard
   - Run: `python manage.py migrate`
   - Run: `python manage.py createsuperuser`

### Step 3: Your site is live! 🎉
Visit: `https://chama-app.onrender.com`

---

## 🔑 Generate Secret Key
```bash
python generate_secret_key.py
```

---

## 🌐 Free Domain Options

### Option 1: Use Render's Free Subdomain
- Automatically: `your-app-name.onrender.com`
- Free HTTPS included ✅

### Option 2: Freenom (Free Domain)
- https://www.freenom.com
- Get `.tk`, `.ml`, `.ga`, `.cf` domains for free
- Point to Render's IP or add as custom domain

### Option 3: No-IP (Free Dynamic DNS)
- https://www.noip.com
- Free subdomain that you can update

---

## 📋 Pre-Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Generated new SECRET_KEY
- [ ] Updated ALLOWED_HOSTS
- [ ] Set DEBUG=False
- [ ] Created database (PostgreSQL)
- [ ] Added environment variables
- [ ] Run migrations after deployment
- [ ] Created superuser

---

## 🆘 Quick Troubleshooting

**Static files not loading?**
- Check WhiteNoise is installed
- Verify `collectstatic` ran during build

**Database error?**
- Verify DATABASE_URL is correct
- Check if migrations ran

**500 Error?**
- Check Render logs
- Verify DEBUG=False and ALLOWED_HOSTS set

---

## 📚 Full Guide
See `DEPLOYMENT_GUIDE.md` for detailed instructions.


