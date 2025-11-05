# JosephBank AI - Chama Management Backend

A Django backend for the JosephBank AI Chama management platform, providing user registration, authentication, and profile management for Chama members and MSMEs.

## Features

- **Custom User Model**: Extended user model with Chama-specific fields
- **User Registration & Authentication**: Complete signup and login system
- **Profile Management**: Comprehensive user profiles with business information
- **REST API**: Full API endpoints for frontend integration
- **Admin Interface**: Django admin for user management
- **Responsive Templates**: Beautiful, mobile-friendly authentication pages

## Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package installer)

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd "C:\Users\hp\my projects\chama"
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1  # On Windows PowerShell
   # or
   .\venv\Scripts\activate.bat  # On Windows Command Prompt
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the development server**
   ```bash
   python manage.py runserver
   ```

The server will start at `http://127.0.0.1:8000/`

## Project Structure

```
chama/
├── chama_backend/          # Django project settings
│   ├── settings.py        # Main configuration
│   ├── urls.py           # URL routing
│   └── wsgi.py           # WSGI configuration
├── accounts/              # User management app
│   ├── models.py         # Custom User and UserProfile models
│   ├── views.py          # Authentication views and API endpoints
│   ├── forms.py          # Registration and profile forms
│   ├── admin.py          # Admin interface configuration
│   └── urls.py           # Account-specific URLs
├── templates/            # HTML templates
│   ├── index.html        # Main frontend page
│   └── accounts/         # Authentication templates
│       ├── login.html    # Login page
│       ├── register.html # Registration page
│       └── dashboard.html # User dashboard
├── static/               # Static files (CSS, JS, images)
├── media/                # User uploaded files
├── requirements.txt      # Python dependencies
└── manage.py            # Django management script
```

## API Endpoints

### Authentication

- **POST** `/api/accounts/register/` - User registration
- **POST** `/api/accounts/login/` - User login
- **POST** `/api/accounts/logout/` - User logout
- **GET** `/api/accounts/profile/` - Get user profile

### Web Pages

- **GET** `/` - Home page (serves frontend)
- **GET** `/accounts/register/` - Registration page
- **GET** `/accounts/login/` - Login page
- **GET** `/accounts/dashboard/` - User dashboard
- **GET** `/accounts/profile/` - Profile management
- **GET** `/admin/` - Django admin interface

## User Model Features

The custom User model includes:

### Basic Information
- Email (unique, used for login)
- Username, First Name, Last Name
- Phone Number (unique)
- Gender, Date of Birth, Marital Status

### Address Information
- Address, City, County, Postal Code

### Business Information (for MSMEs)
- Business Name, Type, Registration Number

### Profile Information
- Profile Picture, Bio
- Verification Status

### Emergency Contact
- Contact Name, Phone, Relationship

### UserProfile Model
- Monthly Income, Employment Status
- Chama Preferences (contribution amount, meeting day)
- Interests and Additional Information

## API Usage Examples

### Registration
```python
import requests

data = {
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+254700123456",
    "password1": "SecurePass123!",
    "password2": "SecurePass123!"
}

response = requests.post("http://127.0.0.1:8000/api/accounts/register/", json=data)
print(response.json())
```

### Login
```python
data = {
    "email": "john@example.com",
    "password": "SecurePass123!"
}

response = requests.post("http://127.0.0.1:8000/api/accounts/login/", json=data)
token = response.json()['token']
```

### Get Profile (with authentication)
```python
headers = {'Authorization': f'Token {token}'}
response = requests.get("http://127.0.0.1:8000/api/accounts/profile/", headers=headers)
print(response.json())
```

## Testing

Run the API test script to verify functionality:

```bash
python test_api.py
```

This will test:
- User registration
- User login
- Profile retrieval

## Admin Access

Access the Django admin at `http://127.0.0.1:8000/admin/`

Default superuser credentials:
- Email: `admin@josephbank.ai`
- Password: `AdminPass123!`

## Configuration

### Environment Variables

The following settings can be customized in `chama_backend/settings.py`:

- `DEBUG`: Set to `False` in production
- `SECRET_KEY`: Generate a new secret key for production
- `ALLOWED_HOSTS`: Add your domain for production
- `CORS_ALLOWED_ORIGINS`: Configure CORS for your frontend domain

### Database

By default, the project uses SQLite. For production, consider using PostgreSQL or MySQL by updating the `DATABASES` setting.

## Next Steps

1. **Chama Management**: Create models and views for Chama groups
2. **Financial Training**: Add training modules and progress tracking
3. **Loan System**: Implement loan applications and management
4. **Document Upload**: Add eKYC document upload functionality
5. **Notifications**: Implement email/SMS notifications
6. **Mobile App**: Create mobile app using the API endpoints

## Support

For questions or issues, please contact the development team or create an issue in the project repository.

---

**JosephBank AI** - Empowering financial growth through Chama management
