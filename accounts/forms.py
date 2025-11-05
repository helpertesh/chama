from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from .models import UserProfile, KYCDocument, UserPhoto, KYCVerification

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    """
    Custom user registration form with additional fields
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email'
        })
    )
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name',
            'autocomplete': 'given-name'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name',
            'autocomplete': 'family-name'
        })
    )
    
    phone_number = forms.CharField(
        max_length=17,
        required=True,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+254700000000',
            'autocomplete': 'tel'
        })
    )
    
    gender = forms.ChoiceField(
        choices=User.GENDER_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'autocomplete': 'bday'
        })
    )
    
    marital_status = forms.ChoiceField(
        choices=User.MARITAL_STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Enter your address',
            'autocomplete': 'street-address'
        })
    )
    
    city = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City',
            'autocomplete': 'address-level2'
        })
    )
    
    county = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'County',
            'autocomplete': 'address-level1'
        })
    )
    
    postal_code = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Postal code',
            'autocomplete': 'postal-code'
        })
    )
    
    business_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Business name (if applicable)'
        })
    )
    
    business_type = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Type of business'
        })
    )
    
    bio = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Tell us about yourself...',
            'maxlength': '500'
        })
    )
    
    emergency_contact_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Emergency contact name'
        })
    )
    
    emergency_contact_phone = forms.CharField(
        max_length=17,
        required=False,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+254700000000'
        })
    )
    
    emergency_contact_relationship = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Relationship (e.g., Spouse, Parent, Sibling)'
        })
    )
    
    password1 = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'new-password'
        }),
        help_text=_("Your password must contain at least 8 characters.")
    )
    
    password2 = forms.CharField(
        label=_("Password confirmation"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
            'autocomplete': 'new-password'
        }),
        help_text=_("Enter the same password as before, for verification.")
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 
                 'gender', 'date_of_birth', 'marital_status', 'address', 'city', 
                 'county', 'postal_code', 'business_name', 'business_type', 'bio',
                 'emergency_contact_name', 'emergency_contact_phone', 
                 'emergency_contact_relationship')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Username',
            'autocomplete': 'username'
        })
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(_("A user with this email already exists."))
        return email
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exists():
            raise ValidationError(_("A user with this phone number already exists."))
        return phone_number
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError(_("A user with this username already exists."))
        return username
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone_number = self.cleaned_data['phone_number']
        user.gender = self.cleaned_data.get('gender')
        user.date_of_birth = self.cleaned_data.get('date_of_birth')
        user.marital_status = self.cleaned_data.get('marital_status')
        user.address = self.cleaned_data.get('address')
        user.city = self.cleaned_data.get('city')
        user.county = self.cleaned_data.get('county')
        user.postal_code = self.cleaned_data.get('postal_code')
        user.business_name = self.cleaned_data.get('business_name')
        user.business_type = self.cleaned_data.get('business_type')
        user.bio = self.cleaned_data.get('bio')
        user.emergency_contact_name = self.cleaned_data.get('emergency_contact_name')
        user.emergency_contact_phone = self.cleaned_data.get('emergency_contact_phone')
        user.emergency_contact_relationship = self.cleaned_data.get('emergency_contact_relationship')
        
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.create(user=user)
            # Create KYC verification record
            KYCVerification.objects.create(user=user)
        
        return user


class CustomAuthenticationForm(AuthenticationForm):
    """
    Custom login form with improved styling
    """
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'current-password'
        })
    )
    
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )


class CustomPasswordChangeForm(PasswordChangeForm):
    """
    Custom password change form with improved styling
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Current password',
            'autocomplete': 'current-password'
        })
        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'New password',
            'autocomplete': 'new-password'
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm new password',
            'autocomplete': 'new-password'
        })


class CustomPasswordResetForm(PasswordResetForm):
    """
    Custom password reset form with improved styling
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email'
        })
    )


class CustomSetPasswordForm(SetPasswordForm):
    """
    Custom set password form with improved styling
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'New password',
            'autocomplete': 'new-password'
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm new password',
            'autocomplete': 'new-password'
        })


class UserProfileForm(forms.ModelForm):
    """
    Form for updating user profile information
    """
    class Meta:
        model = UserProfile
        fields = ['monthly_income', 'employment_status', 'employer_name', 
                 'preferred_contribution_amount', 'preferred_meeting_day', 'interests']
        widgets = {
            'monthly_income': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Monthly income in KSh'
            }),
            'employment_status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'employer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Employer name'
            }),
            'preferred_contribution_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Preferred contribution amount in KSh'
            }),
            'preferred_meeting_day': forms.Select(attrs={
                'class': 'form-control'
            }),
            'interests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Areas of interest for training and development'
            })
        }


class KYCDocumentForm(forms.ModelForm):
    """
    Form for uploading KYC documents
    """
    class Meta:
        model = KYCDocument
        fields = ['document_type', 'front_image', 'back_image', 'document_number', 
                 'expiry_date', 'issue_date']
        widgets = {
            'document_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'front_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,.pdf'
            }),
            'back_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,.pdf'
            }),
            'document_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Document number'
            }),
            'expiry_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'issue_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            })
        }


class UserPhotoForm(forms.ModelForm):
    """
    Form for uploading user photos
    """
    class Meta:
        model = UserPhoto
        fields = ['photo']
        widgets = {
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'capture': 'camera'
            })
        }


class UserUpdateForm(forms.ModelForm):
    """
    Form for updating basic user information
    """
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number', 'gender', 
                 'date_of_birth', 'marital_status', 'address', 'city', 
                 'county', 'postal_code', 'business_name', 'business_type', 
                 'bio', 'emergency_contact_name', 'emergency_contact_phone', 
                 'emergency_contact_relationship']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'given-name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'family-name'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+254700000000',
                'autocomplete': 'tel'
            }),
            'gender': forms.Select(attrs={
                'class': 'form-control'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'autocomplete': 'bday'
            }),
            'marital_status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'autocomplete': 'street-address'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'address-level2'
            }),
            'county': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'address-level1'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'postal-code'
            }),
            'business_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'business_type': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'maxlength': '500'
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'emergency_contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+254700000000'
            }),
            'emergency_contact_relationship': forms.TextInput(attrs={
                'class': 'form-control'
            })
        }
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if phone_number and User.objects.filter(phone_number=phone_number).exclude(pk=self.instance.pk).exists():
            raise ValidationError(_("A user with this phone number already exists."))
        return phone_number


class CameraPhotoForm(forms.Form):
    """
    Form for camera-captured photos
    """
    photo_data = forms.CharField(
        widget=forms.HiddenInput()
    )
    
    def clean_photo_data(self):
        photo_data = self.cleaned_data.get('photo_data')
        if not photo_data or not photo_data.startswith('data:image/'):
            raise ValidationError(_("Invalid photo data format."))
        return photo_data


class KYCVerificationForm(forms.ModelForm):
    """
    Form for KYC verification (admin use)
    """
    class Meta:
        model = KYCVerification
        fields = ['status', 'verification_notes']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'verification_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Add verification notes...'
            })
        }


class IntegratedRegistrationForm(forms.Form):
    """
    Multi-step registration form with integrated eKYC
    """
    # Step 1: Basic Information
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'autocomplete': 'username'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email'
        })
    )
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name',
            'autocomplete': 'given-name'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name',
            'autocomplete': 'family-name'
        })
    )
    
    phone_number = forms.CharField(
        max_length=17,
        required=True,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+254700000000',
            'autocomplete': 'tel'
        })
    )
    
    password1 = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'new-password'
        }),
        help_text=_("Your password must contain at least 8 characters.")
    )
    
    password2 = forms.CharField(
        label=_("Password confirmation"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
            'autocomplete': 'new-password'
        }),
        help_text=_("Enter the same password as before, for verification.")
    )
    
    # Step 2: Additional Information
    gender = forms.ChoiceField(
        choices=User.GENDER_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'autocomplete': 'bday'
        })
    )
    
    marital_status = forms.ChoiceField(
        choices=User.MARITAL_STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Enter your address',
            'autocomplete': 'street-address'
        })
    )
    
    city = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City',
            'autocomplete': 'address-level2'
        })
    )
    
    county = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'County',
            'autocomplete': 'address-level1'
        })
    )
    
    postal_code = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Postal code',
            'autocomplete': 'postal-code'
        })
    )
    
    business_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Business name (if applicable)'
        })
    )
    
    business_type = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Type of business'
        })
    )
    
    # Step 3: eKYC Documents
    document_type = forms.ChoiceField(
        choices=KYCDocument.DOCUMENT_TYPES,
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    document_number = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Document number'
        })
    )
    
    front_image = forms.ImageField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*,.pdf'
        })
    )
    
    back_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*,.pdf'
        })
    )
    
    expiry_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    issue_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    # Step 4: Photo
    photo = forms.ImageField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
            'capture': 'camera'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(_("A user with this email already exists."))
        return email
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exists():
            raise ValidationError(_("A user with this phone number already exists."))
        return phone_number
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError(_("A user with this username already exists."))
        return username
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise ValidationError(_("Passwords don't match."))
        
        return cleaned_data
    
    def save(self):
        # Create user
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone_number=self.cleaned_data['phone_number'],
            gender=self.cleaned_data.get('gender'),
            date_of_birth=self.cleaned_data.get('date_of_birth'),
            marital_status=self.cleaned_data.get('marital_status'),
            address=self.cleaned_data.get('address'),
            city=self.cleaned_data.get('city'),
            county=self.cleaned_data.get('county'),
            postal_code=self.cleaned_data.get('postal_code'),
            business_name=self.cleaned_data.get('business_name'),
            business_type=self.cleaned_data.get('business_type'),
        )
        
        # Create user profile
        UserProfile.objects.create(user=user)
        
        # Create KYC verification record
        kyc_verification = KYCVerification.objects.create(user=user)
        
        # Create KYC document
        document = KYCDocument.objects.create(
            user=user,
            document_type=self.cleaned_data['document_type'],
            document_number=self.cleaned_data['document_number'],
            front_image=self.cleaned_data['front_image'],
            back_image=self.cleaned_data.get('back_image'),
            expiry_date=self.cleaned_data.get('expiry_date'),
            issue_date=self.cleaned_data.get('issue_date'),
        )
        
        # Create user photo
        photo = UserPhoto.objects.create(
            user=user,
            photo=self.cleaned_data['photo']
        )
        
        # Update KYC verification status
        kyc_verification.document_uploaded = True
        kyc_verification.photo_taken = True
        kyc_verification.update_status()
        
        return user