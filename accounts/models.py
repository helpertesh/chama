from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.core.validators import RegexValidator, FileExtensionValidator


class UserManager(BaseUserManager):
    """
    Custom user manager for User model
    """
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model for Chama members with additional fields
    """
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('S', 'Single'),
        ('M', 'Married'),
        ('D', 'Divorced'),
        ('W', 'Widowed'),
    ]
    
    # Override email field to make it unique
    email = models.EmailField(unique=True)
    
    # Custom manager
    objects = UserManager()
    
    # Basic Information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        unique=True,
        help_text="Phone number with country code"
    )
    
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        null=True
    )
    
    date_of_birth = models.DateField(blank=True, null=True)
    
    marital_status = models.CharField(
        max_length=1,
        choices=MARITAL_STATUS_CHOICES,
        blank=True,
        null=True
    )
    
    # Address Information
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    county = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    
    # Business Information (for MSMEs)
    business_name = models.CharField(max_length=200, blank=True, null=True)
    business_type = models.CharField(max_length=100, blank=True, null=True)
    business_registration_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Profile Information
    # profile_picture = models.ImageField(
    #     upload_to='profile_pictures/',
    #     blank=True,
    #     null=True
    # )
    
    bio = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Brief description about yourself"
    )
    
    # User Roles
    ROLE_CHOICES = [
        ('member', 'Member (Individual User)'),
        ('treasurer', 'Treasurer (Chama Leader)'),
        ('admin', 'Administrator'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='member',
        help_text="User role in the system"
    )
    
    # Verification Status
    is_verified = models.BooleanField(default=False)
    verification_documents_uploaded = models.BooleanField(default=False)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact_phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        null=True
    )
    emergency_contact_relationship = models.CharField(max_length=50, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Override username field to use email
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name', 'phone_number']
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def is_msme_owner(self):
        return bool(self.business_name)
    
    def get_verification_status(self):
        """Return verification status based on uploaded documents"""
        return {
            'is_verified': self.is_verified,
            'documents_uploaded': self.verification_documents_uploaded,
            'can_access_loans': self.is_verified and self.verification_documents_uploaded
        }


class UserProfile(models.Model):
    """
    Extended profile information for users
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Financial Information
    monthly_income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Monthly income in KSh"
    )
    
    employment_status = models.CharField(
        max_length=50,
        choices=[
            ('employed', 'Employed'),
            ('self_employed', 'Self Employed'),
            ('unemployed', 'Unemployed'),
            ('student', 'Student'),
            ('retired', 'Retired'),
        ],
        blank=True,
        null=True
    )
    
    employer_name = models.CharField(max_length=200, blank=True, null=True)
    
    # Chama Preferences
    preferred_contribution_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Preferred monthly contribution amount in KSh"
    )
    
    preferred_meeting_day = models.CharField(
        max_length=20,
        choices=[
            ('monday', 'Monday'),
            ('tuesday', 'Tuesday'),
            ('wednesday', 'Wednesday'),
            ('thursday', 'Thursday'),
            ('friday', 'Friday'),
            ('saturday', 'Saturday'),
            ('sunday', 'Sunday'),
        ],
        blank=True,
        null=True
    )
    
    # Additional Information
    interests = models.TextField(
        blank=True,
        null=True,
        help_text="Areas of interest for training and development"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile for {self.user.full_name}"


# eKYC Models
def user_document_upload_path(instance, filename):
    """Generate upload path for user documents"""
    return f'kyc_documents/{instance.user.id}/{filename}'


def user_photo_upload_path(instance, filename):
    """Generate upload path for user photos"""
    return f'user_photos/{instance.user.id}/{filename}'


class KYCDocument(models.Model):
    """
    Model to store KYC verification documents
    """
    DOCUMENT_TYPES = [
        ('national_id', 'National ID'),
        ('passport', 'Passport'),
        ('drivers_license', 'Driver\'s License'),
        ('voters_card', 'Voter\'s Card'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('requires_resubmission', 'Requires Resubmission'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='kyc_documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    
    # Document images
    front_image = models.ImageField(
        upload_to=user_document_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'pdf'])],
        help_text="Front side of the document"
    )
    
    back_image = models.ImageField(
        upload_to=user_document_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'pdf'])],
        blank=True,
        null=True,
        help_text="Back side of the document (if applicable)"
    )
    
    # Document details
    document_number = models.CharField(max_length=50, blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)
    issue_date = models.DateField(blank=True, null=True)
    
    # Verification status
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_documents')
    reviewed_at = models.DateTimeField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    
    # Metadata
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'KYC Document'
        verbose_name_plural = 'KYC Documents'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.get_document_type_display()}"
    
    @property
    def is_approved(self):
        return self.status == 'approved'
    
    @property
    def is_pending(self):
        return self.status == 'pending'


class UserPhoto(models.Model):
    """
    Model to store user photos taken during KYC process
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('requires_resubmission', 'Requires Resubmission'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_photos')
    
    # Photo taken with camera
    photo = models.ImageField(
        upload_to=user_photo_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        help_text="Photo taken with camera for verification"
    )
    
    # Verification status
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_photos')
    reviewed_at = models.DateTimeField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    
    # Metadata
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Photo'
        verbose_name_plural = 'User Photos'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.user.full_name} - Photo"
    
    @property
    def is_approved(self):
        return self.status == 'approved'


class KYCVerification(models.Model):
    """
    Model to track overall KYC verification status for a user
    """
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('pending_review', 'Pending Review'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='kyc_verification')
    
    # Overall status
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='not_started')
    
    # Verification steps completed
    document_uploaded = models.BooleanField(default=False)
    photo_taken = models.BooleanField(default=False)
    document_verified = models.BooleanField(default=False)
    photo_verified = models.BooleanField(default=False)
    
    # Verification details
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_users')
    verified_at = models.DateTimeField(blank=True, null=True)
    verification_notes = models.TextField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'KYC Verification'
        verbose_name_plural = 'KYC Verifications'
    
    def __str__(self):
        return f"{self.user.full_name} - {self.get_status_display()}"
    
    @property
    def is_verified(self):
        return self.status == 'verified'
    
    @property
    def can_access_loans(self):
        """Check if user can access loan services based on verification status"""
        return self.is_verified and self.document_verified and self.photo_verified
    
    def update_status(self):
        """Update overall status based on individual verification steps"""
        if self.document_verified and self.photo_verified:
            self.status = 'verified'
        elif self.document_uploaded and self.photo_taken:
            self.status = 'pending_review'
        elif self.document_uploaded or self.photo_taken:
            self.status = 'in_progress'
        else:
            self.status = 'not_started'
        self.save()


class UserActivity(models.Model):
    """
    Model to track user activities across the platform
    """
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('profile_update', 'Profile Update'),
        ('kyc_upload', 'KYC Document Upload'),
        ('kyc_photo', 'KYC Photo Upload'),
        ('training_watch', 'Training Video Watched'),
        ('training_complete', 'Training Module Completed'),
        ('chama_join', 'Joined Chama'),
        ('chama_create', 'Created Chama'),
        ('contribution_made', 'Made Contribution'),
        ('loan_apply', 'Applied for Loan'),
        ('loan_repay', 'Loan Repayment'),
        ('admin_action', 'Admin Action'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    description = models.TextField(help_text="Description of the activity")
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional activity data")
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.get_activity_type_display()}"


class UserProfile(models.Model):
    """
    Extended profile information for users
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Financial Information
    monthly_income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Monthly income in KSh"
    )
    
    employment_status = models.CharField(
        max_length=50,
        choices=[
            ('employed', 'Employed'),
            ('self_employed', 'Self Employed'),
            ('unemployed', 'Unemployed'),
            ('student', 'Student'),
            ('retired', 'Retired'),
        ],
        blank=True,
        null=True
    )
    
    employer_name = models.CharField(max_length=200, blank=True, null=True)
    
    # Chama Preferences
    preferred_contribution_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Preferred monthly contribution amount in KSh"
    )
    
    preferred_meeting_day = models.CharField(
        max_length=20,
        choices=[
            ('monday', 'Monday'),
            ('tuesday', 'Tuesday'),
            ('wednesday', 'Wednesday'),
            ('thursday', 'Thursday'),
            ('friday', 'Friday'),
            ('saturday', 'Saturday'),
            ('sunday', 'Sunday'),
        ],
        blank=True,
        null=True
    )
    
    # Additional Information
    interests = models.TextField(
        blank=True,
        null=True,
        help_text="Areas of interest for training and development"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile for {self.user.full_name}"