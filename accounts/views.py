from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
import json
import base64
import os
from django.core.files.base import ContentFile
from django.conf import settings

from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm, UserUpdateForm, KYCDocumentForm, UserPhotoForm, CameraPhotoForm, KYCVerificationForm, IntegratedRegistrationForm
from .models import User, UserProfile, KYCDocument, UserPhoto, KYCVerification


class RegisterView(View):
    """
    User registration view
    """
    template_name = 'accounts/register.html'
    form_class = CustomUserCreationForm
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('accounts:dashboard')
        
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Please complete your identity verification to access all features.')
            return redirect('accounts:kyc_dashboard')
        
        return render(request, self.template_name, {'form': form})


class IntegratedRegisterView(View):
    """
    Integrated registration view with eKYC
    """
    template_name = 'accounts/integrated_register.html'
    form_class = IntegratedRegistrationForm
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('accounts:dashboard')
        
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = self.form_class(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully with eKYC verification! Your documents are being reviewed.')
            return redirect('accounts:dashboard')
        
        return render(request, self.template_name, {'form': form})


class CustomLoginView(LoginView):
    """
    Custom login view
    """
    template_name = 'accounts/login.html'
    form_class = CustomAuthenticationForm
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('training:dashboard')
    
    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().first_name}!')
        return super().form_valid(form)


class CustomLogoutView(LogoutView):
    """
    Custom logout view
    """
    next_page = reverse_lazy('home')
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'You have been logged out successfully.')
        return super().dispatch(request, *args, **kwargs)


@login_required
def dashboard(request):
    """
    User dashboard view
    """
    user = request.user
    profile = getattr(user, 'profile', None)
    
    # Get user's chamas (placeholder for now)
    user_chamas = []  # This will be populated when we create the chamas app
    
    context = {
        'user': user,
        'profile': profile,
        'chamas': user_chamas,
        'stats': {
            'total_chamas': len(user_chamas),
            'total_savings': 0,  # This will be calculated from chama contributions
            'training_progress': 0,  # This will be calculated from training modules
            'active_loans': 0,  # This will be calculated from loan applications
        }
    }
    
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """
    User profile view
    """
    user = request.user
    profile = getattr(user, 'profile', None)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': user,
        'profile': profile,
    }
    
    return render(request, 'accounts/profile.html', context)


# API Views for frontend integration
@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    """
    API endpoint for user registration
    """
    try:
        data = json.loads(request.body)
        form = CustomUserCreationForm(data)
        
        if form.is_valid():
            user = form.save()
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'success': True,
                'message': 'Account created successfully',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone_number': user.phone_number,
                }
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'success': False,
                'errors': form.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    """
    API endpoint for user login
    """
    try:
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return Response({
                'success': False,
                'message': 'Email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'success': True,
                'message': 'Login successful',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone_number': user.phone_number,
                    'is_verified': user.is_verified,
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': 'Invalid email or password'
            }, status=status.HTTP_401_UNAUTHORIZED)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def api_logout(request):
    """
    API endpoint for user logout
    """
    try:
        # Delete the token
        request.user.auth_token.delete()
        
        return Response({
            'success': True,
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def api_user_profile(request):
    """
    API endpoint to get user profile
    """
    try:
        user = request.user
        profile = getattr(user, 'profile', None)
        
        user_data = {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'phone_number': user.phone_number,
            'gender': user.gender,
            'date_of_birth': user.date_of_birth,
            'marital_status': user.marital_status,
            'address': user.address,
            'city': user.city,
            'county': user.county,
            'postal_code': user.postal_code,
            'business_name': user.business_name,
            'business_type': user.business_type,
            'business_registration_number': user.business_registration_number,
            'bio': user.bio,
            'is_verified': user.is_verified,
            'verification_documents_uploaded': user.verification_documents_uploaded,
            'emergency_contact_name': user.emergency_contact_name,
            'emergency_contact_phone': user.emergency_contact_phone,
            'emergency_contact_relationship': user.emergency_contact_relationship,
            'created_at': user.created_at,
        }
        
        if profile:
            user_data.update({
                'monthly_income': profile.monthly_income,
                'employment_status': profile.employment_status,
                'employer_name': profile.employer_name,
                'preferred_contribution_amount': profile.preferred_contribution_amount,
                'preferred_meeting_day': profile.preferred_meeting_day,
                'interests': profile.interests,
            })
        
        return Response({
            'success': True,
            'user': user_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# eKYC Views
@login_required
def kyc_dashboard(request):
    """
    KYC dashboard showing verification status and steps
    """
    user = request.user
    
    # Get or create KYC verification record
    kyc_verification, created = KYCVerification.objects.get_or_create(user=user)
    
    # Get user's documents and photos
    documents = KYCDocument.objects.filter(user=user).order_by('-uploaded_at')
    photos = UserPhoto.objects.filter(user=user).order_by('-uploaded_at')
    
    context = {
        'user': user,
        'kyc_verification': kyc_verification,
        'documents': documents,
        'photos': photos,
        'verification_steps': [
            {
                'name': 'Upload ID Document',
                'completed': kyc_verification.document_uploaded,
                'verified': kyc_verification.document_verified,
                'url': 'kyc_upload_document'
            },
            {
                'name': 'Take Photo',
                'completed': kyc_verification.photo_taken,
                'verified': kyc_verification.photo_verified,
                'url': 'kyc_take_photo'
            },
            {
                'name': 'Verification Review',
                'completed': kyc_verification.status in ['verified', 'rejected'],
                'verified': kyc_verification.is_verified,
                'url': None
            }
        ]
    }
    
    return render(request, 'accounts/kyc_dashboard.html', context)


@login_required
def kyc_upload_document(request):
    """
    Upload KYC document (ID, Passport, etc.)
    """
    user = request.user
    
    if request.method == 'POST':
        form = KYCDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.user = user
            document.save()
            
            # Update KYC verification status
            kyc_verification, created = KYCVerification.objects.get_or_create(user=user)
            kyc_verification.document_uploaded = True
            kyc_verification.update_status()
            
            messages.success(request, 'Document uploaded successfully! It will be reviewed shortly.')
            return redirect('accounts:kyc_dashboard')
    else:
        form = KYCDocumentForm()
    
    context = {
        'form': form,
        'user': user,
    }
    
    return render(request, 'accounts/kyc_upload_document.html', context)


@login_required
def kyc_take_photo(request):
    """
    Take user photo with camera or upload from device
    """
    user = request.user
    
    if request.method == 'POST':
        form = UserPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.user = user
            photo.save()
            
            # Update KYC verification status
            kyc_verification, created = KYCVerification.objects.get_or_create(user=user)
            kyc_verification.photo_taken = True
            kyc_verification.update_status()
            
            messages.success(request, 'Photo uploaded successfully! It will be reviewed shortly.')
            return redirect('accounts:kyc_dashboard')
    else:
        form = UserPhotoForm()
    
    context = {
        'form': form,
        'user': user,
    }
    
    return render(request, 'accounts/kyc_take_photo.html', context)


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def kyc_capture_photo(request):
    """
    Handle camera-captured photo upload
    """
    try:
        data = json.loads(request.body)
        photo_data = data.get('photo_data')
        
        if not photo_data:
            return JsonResponse({'success': False, 'message': 'No photo data provided'}, status=400)
        
        # Decode base64 image data
        if photo_data.startswith('data:image/'):
            format, imgstr = photo_data.split(';base64,')
            ext = format.split('/')[-1]
            
            # Create file from base64 data
            photo_file = ContentFile(base64.b64decode(imgstr), name=f'camera_photo.{ext}')
            
            # Save photo
            photo = UserPhoto.objects.create(
                user=request.user,
                photo=photo_file
            )
            
            # Update KYC verification status
            kyc_verification, created = KYCVerification.objects.get_or_create(user=request.user)
            kyc_verification.photo_taken = True
            kyc_verification.update_status()
            
            return JsonResponse({
                'success': True,
                'message': 'Photo captured successfully!',
                'photo_id': photo.id
            })
        
        else:
            return JsonResponse({'success': False, 'message': 'Invalid photo format'}, status=400)
            
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@login_required
def kyc_document_detail(request, document_id):
    """
    View details of a specific KYC document
    """
    document = get_object_or_404(KYCDocument, id=document_id, user=request.user)
    
    context = {
        'document': document,
        'user': request.user,
    }
    
    return render(request, 'accounts/kyc_document_detail.html', context)


# API Views for eKYC
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_kyc_status(request):
    """
    Get KYC verification status for the authenticated user
    """
    try:
        kyc_verification, created = KYCVerification.objects.get_or_create(user=request.user)
        
        documents = KYCDocument.objects.filter(user=request.user)
        photos = UserPhoto.objects.filter(user=request.user)
        
        return Response({
            'success': True,
            'kyc_status': {
                'status': kyc_verification.status,
                'is_verified': kyc_verification.is_verified,
                'can_access_loans': kyc_verification.can_access_loans,
                'document_uploaded': kyc_verification.document_uploaded,
                'photo_taken': kyc_verification.photo_taken,
                'document_verified': kyc_verification.document_verified,
                'photo_verified': kyc_verification.photo_verified,
                'verification_notes': kyc_verification.verification_notes,
                'verified_at': kyc_verification.verified_at,
            },
            'documents': [
                {
                    'id': doc.id,
                    'document_type': doc.document_type,
                    'status': doc.status,
                    'uploaded_at': doc.uploaded_at,
                    'front_image_url': doc.front_image.url if doc.front_image else None,
                    'back_image_url': doc.back_image.url if doc.back_image else None,
                }
                for doc in documents
            ],
            'photos': [
                {
                    'id': photo.id,
                    'status': photo.status,
                    'uploaded_at': photo.uploaded_at,
                    'photo_url': photo.photo.url if photo.photo else None,
                }
                for photo in photos
            ]
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_upload_document(request):
    """
    API endpoint for uploading KYC documents
    """
    try:
        form = KYCDocumentForm(request.POST, request.FILES)
        
        if form.is_valid():
            document = form.save(commit=False)
            document.user = request.user
            document.save()
            
            # Update KYC verification status
            kyc_verification, created = KYCVerification.objects.get_or_create(user=request.user)
            kyc_verification.document_uploaded = True
            kyc_verification.update_status()
            
            return Response({
                'success': True,
                'message': 'Document uploaded successfully',
                'document_id': document.id,
                'status': document.status
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'success': False,
                'errors': form.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_capture_photo(request):
    """
    API endpoint for capturing photo with camera
    """
    try:
        data = json.loads(request.body)
        photo_data = data.get('photo_data')
        
        if not photo_data:
            return Response({
                'success': False,
                'message': 'No photo data provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Decode base64 image data
        if photo_data.startswith('data:image/'):
            format, imgstr = photo_data.split(';base64,')
            ext = format.split('/')[-1]
            
            # Create file from base64 data
            photo_file = ContentFile(base64.b64decode(imgstr), name=f'camera_photo.{ext}')
            
            # Save photo
            photo = UserPhoto.objects.create(
                user=request.user,
                photo=photo_file
            )
            
            # Update KYC verification status
            kyc_verification, created = KYCVerification.objects.get_or_create(user=request.user)
            kyc_verification.photo_taken = True
            kyc_verification.update_status()
            
            return Response({
                'success': True,
                'message': 'Photo captured successfully',
                'photo_id': photo.id,
                'photo_url': photo.photo.url
            }, status=status.HTTP_201_CREATED)
        
        else:
            return Response({
                'success': False,
                'message': 'Invalid photo format'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Admin Views for KYC Management
@staff_member_required
def admin_kyc_dashboard(request):
    """
    Admin dashboard for KYC verification management
    """
    # Get statistics
    total_verifications = KYCVerification.objects.count()
    pending_verifications = KYCVerification.objects.filter(status='pending_review').count()
    verified_users = KYCVerification.objects.filter(status='verified').count()
    rejected_verifications = KYCVerification.objects.filter(status='rejected').count()
    
    # Get recent verifications
    recent_verifications = KYCVerification.objects.select_related('user').order_by('-updated_at')[:10]
    
    # Get pending documents and photos
    pending_documents = KYCDocument.objects.filter(status='pending').select_related('user')[:5]
    pending_photos = UserPhoto.objects.filter(status='pending').select_related('user')[:5]
    
    context = {
        'stats': {
            'total_verifications': total_verifications,
            'pending_verifications': pending_verifications,
            'verified_users': verified_users,
            'rejected_verifications': rejected_verifications,
        },
        'recent_verifications': recent_verifications,
        'pending_documents': pending_documents,
        'pending_photos': pending_photos,
    }
    
    return render(request, 'admin/kyc_dashboard.html', context)


@staff_member_required
def admin_verify_document(request, document_id):
    """
    Admin view to verify or reject a document
    """
    document = get_object_or_404(KYCDocument, id=document_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        rejection_reason = request.POST.get('rejection_reason', '')
        
        if action == 'approve':
            document.status = 'approved'
            document.reviewed_by = request.user
            document.reviewed_at = timezone.now()
            document.rejection_reason = None
            document.save()
            
            # Update KYC verification
            kyc_verification = document.user.kyc_verification
            kyc_verification.document_verified = True
            kyc_verification.update_status()
            
            messages.success(request, f'Document for {document.user.full_name} has been approved.')
            
        elif action == 'reject':
            document.status = 'rejected'
            document.reviewed_by = request.user
            document.reviewed_at = timezone.now()
            document.rejection_reason = rejection_reason
            document.save()
            
            messages.warning(request, f'Document for {document.user.full_name} has been rejected.')
        
        return redirect('accounts:admin_kyc_dashboard')
    
    context = {
        'document': document,
    }
    
    return render(request, 'admin/verify_document.html', context)


@staff_member_required
def admin_verify_photo(request, photo_id):
    """
    Admin view to verify or reject a photo
    """
    photo = get_object_or_404(UserPhoto, id=photo_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        rejection_reason = request.POST.get('rejection_reason', '')
        
        if action == 'approve':
            photo.status = 'approved'
            photo.reviewed_by = request.user
            photo.reviewed_at = timezone.now()
            photo.rejection_reason = None
            photo.save()
            
            # Update KYC verification
            kyc_verification = photo.user.kyc_verification
            kyc_verification.photo_verified = True
            kyc_verification.update_status()
            
            messages.success(request, f'Photo for {photo.user.full_name} has been approved.')
            
        elif action == 'reject':
            photo.status = 'rejected'
            photo.reviewed_by = request.user
            photo.reviewed_at = timezone.now()
            photo.rejection_reason = rejection_reason
            photo.save()
            
            messages.warning(request, f'Photo for {photo.user.full_name} has been rejected.')
        
        return redirect('accounts:admin_kyc_dashboard')
    
    context = {
        'photo': photo,
    }
    
    return render(request, 'admin/verify_photo.html', context)


@staff_member_required
def admin_verify_user(request, user_id):
    """
    Admin view to approve or reject entire KYC verification
    """
    user = get_object_or_404(User, id=user_id)
    kyc_verification = get_object_or_404(KYCVerification, user=user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        verification_notes = request.POST.get('verification_notes', '')
        
        if action == 'approve':
            kyc_verification.status = 'verified'
            kyc_verification.verified_by = request.user
            kyc_verification.verified_at = timezone.now()
            kyc_verification.verification_notes = verification_notes
            kyc_verification.document_verified = True
            kyc_verification.photo_verified = True
            kyc_verification.save()
            
            # Update user verification status
            user.is_verified = True
            user.verification_documents_uploaded = True
            user.save()
            
            messages.success(request, f'KYC verification for {user.full_name} has been approved.')
            
        elif action == 'reject':
            kyc_verification.status = 'rejected'
            kyc_verification.verified_by = request.user
            kyc_verification.verified_at = timezone.now()
            kyc_verification.verification_notes = verification_notes
            kyc_verification.save()
            
            messages.warning(request, f'KYC verification for {user.full_name} has been rejected.')
        
        return redirect('accounts:admin_kyc_dashboard')
    
    # Get user's documents and photos
    documents = KYCDocument.objects.filter(user=user).order_by('-uploaded_at')
    photos = UserPhoto.objects.filter(user=user).order_by('-uploaded_at')
    
    context = {
        'user': user,
        'kyc_verification': kyc_verification,
        'documents': documents,
        'photos': photos,
    }
    
    return render(request, 'admin/verify_user.html', context)