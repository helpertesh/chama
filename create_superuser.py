import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chama_backend.settings')
django.setup()

from accounts.models import User

# Create superuser
username = 'admin'
email = 'admin@example.com'
password = 'admin123!'

# Check if user already exists
if User.objects.filter(username=username).exists():
    print(f"❌ User '{username}' already exists!")
    print("Please choose a different username or delete the existing one.")
else:
    User.objects.create_superuser(username=username, email=email, password=password)
    print("✅ Superuser created successfully!")
    print(f"   Username: {username}")
    print(f"   Email: {email}")
    print(f"   Password: {password}")
    print("\n⚠️  IMPORTANT: Change this password after first login!")





