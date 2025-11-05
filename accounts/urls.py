from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication URLs
    path('register/', views.RegisterView.as_view(), name='register'),
    path('register-with-ekyc/', views.IntegratedRegisterView.as_view(), name='integrated_register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    
    # Profile URLs
    path('profile/', views.profile_view, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # eKYC URLs
    path('kyc/', views.kyc_dashboard, name='kyc_dashboard'),
    path('kyc/upload-document/', views.kyc_upload_document, name='kyc_upload_document'),
    path('kyc/take-photo/', views.kyc_take_photo, name='kyc_take_photo'),
    path('kyc/capture-photo/', views.kyc_capture_photo, name='kyc_capture_photo'),
    path('kyc/document/<int:document_id>/', views.kyc_document_detail, name='kyc_document_detail'),
    
    # Password reset URLs
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    
    # API URLs
    path('api/register/', views.api_register, name='api_register'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/profile/', views.api_user_profile, name='api_user_profile'),
    path('api/kyc/status/', views.api_kyc_status, name='api_kyc_status'),
    path('api/kyc/upload-document/', views.api_upload_document, name='api_upload_document'),
    path('api/kyc/capture-photo/', views.api_capture_photo, name='api_capture_photo'),
    
    # Admin URLs for KYC Management
    path('admin/kyc/', views.admin_kyc_dashboard, name='admin_kyc_dashboard'),
    path('admin/kyc/document/<int:document_id>/verify/', views.admin_verify_document, name='admin_verify_document'),
    path('admin/kyc/photo/<int:photo_id>/verify/', views.admin_verify_photo, name='admin_verify_photo'),
    path('admin/kyc/user/<int:user_id>/verify/', views.admin_verify_user, name='admin_verify_user'),
]
