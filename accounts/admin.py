from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils import timezone
from .models import User, UserProfile, KYCDocument, UserPhoto, KYCVerification, UserActivity


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin for User model
    """
    list_display = ('email', 'first_name', 'last_name', 'phone_number', 'is_verified', 'is_active', 'date_joined')
    list_filter = ('is_verified', 'is_active', 'is_staff', 'is_superuser', 'gender', 'county', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number', 'business_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Information', {
            'fields': ('username', 'first_name', 'last_name', 'phone_number', 'gender', 'date_of_birth', 'marital_status')
        }),
        ('Address Information', {
            'fields': ('address', 'city', 'county', 'postal_code'),
            'classes': ('collapse',)
        }),
        ('Business Information', {
            'fields': ('business_name', 'business_type', 'business_registration_number'),
            'classes': ('collapse',)
        }),
        ('Profile Information', {
            'fields': ('profile_picture', 'bio'),
            'classes': ('collapse',)
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship'),
            'classes': ('collapse',)
        }),
        ('Verification Status', {
            'fields': ('is_verified', 'verification_documents_uploaded'),
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'first_name', 'last_name', 'phone_number', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ('date_joined', 'last_login')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    Admin for UserProfile model
    """
    list_display = ('user', 'employment_status', 'monthly_income', 'preferred_contribution_amount')
    list_filter = ('employment_status', 'preferred_meeting_day')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'employer_name')
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Financial Information', {
            'fields': ('monthly_income', 'employment_status', 'employer_name')
        }),
        ('Chama Preferences', {
            'fields': ('preferred_contribution_amount', 'preferred_meeting_day')
        }),
        ('Additional Information', {
            'fields': ('interests',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


# Customize admin site
admin.site.site_header = "JosephBank AI Administration"
admin.site.site_title = "JosephBank AI Admin"
admin.site.index_title = "Welcome to JosephBank AI Administration"


@admin.register(KYCDocument)
class KYCDocumentAdmin(admin.ModelAdmin):
    """
    Admin for KYC Document model
    """
    list_display = ('user', 'document_type', 'status', 'uploaded_at', 'reviewed_at', 'document_preview')
    list_filter = ('document_type', 'status', 'uploaded_at', 'reviewed_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'document_number')
    raw_id_fields = ('user', 'reviewed_by')
    readonly_fields = ('uploaded_at', 'updated_at', 'document_preview')
    
    fieldsets = (
        ('Document Information', {
            'fields': ('user', 'document_type', 'document_number', 'issue_date', 'expiry_date')
        }),
        ('Document Images', {
            'fields': ('front_image', 'back_image', 'document_preview')
        }),
        ('Verification Status', {
            'fields': ('status', 'reviewed_by', 'reviewed_at', 'rejection_reason')
        }),
        ('Timestamps', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def document_preview(self, obj):
        if obj.front_image:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 150px;" />',
                obj.front_image.url
            )
        return "No image"
    document_preview.short_description = "Document Preview"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'reviewed_by')


@admin.register(UserPhoto)
class UserPhotoAdmin(admin.ModelAdmin):
    """
    Admin for User Photo model
    """
    list_display = ('user', 'status', 'uploaded_at', 'reviewed_at', 'photo_preview')
    list_filter = ('status', 'uploaded_at', 'reviewed_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    raw_id_fields = ('user', 'reviewed_by')
    readonly_fields = ('uploaded_at', 'updated_at', 'photo_preview')
    
    fieldsets = (
        ('Photo Information', {
            'fields': ('user', 'photo', 'photo_preview')
        }),
        ('Verification Status', {
            'fields': ('status', 'reviewed_by', 'reviewed_at', 'rejection_reason')
        }),
        ('Timestamps', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; border-radius: 50%;" />',
                obj.photo.url
            )
        return "No photo"
    photo_preview.short_description = "Photo Preview"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'reviewed_by')


@admin.register(KYCVerification)
class KYCVerificationAdmin(admin.ModelAdmin):
    """
    Admin for KYC Verification model
    """
    list_display = ('user', 'status', 'document_uploaded', 'photo_taken', 'document_verified', 'photo_verified', 'verified_at')
    list_filter = ('status', 'document_uploaded', 'photo_taken', 'document_verified', 'photo_verified', 'verified_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'verification_notes')
    raw_id_fields = ('user', 'verified_by')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Verification Steps', {
            'fields': ('document_uploaded', 'photo_taken', 'document_verified', 'photo_verified')
        }),
        ('Verification Status', {
            'fields': ('status', 'verified_by', 'verified_at', 'verification_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_verification', 'reject_verification', 'mark_pending']
    
    def approve_verification(self, request, queryset):
        updated = queryset.update(
            status='verified',
            verified_by=request.user,
            verified_at=timezone.now(),
            document_verified=True,
            photo_verified=True
        )
        self.message_user(request, f'{updated} verification(s) approved successfully.')
    approve_verification.short_description = "Approve selected verifications"
    
    def reject_verification(self, request, queryset):
        updated = queryset.update(
            status='rejected',
            verified_by=request.user,
            verified_at=timezone.now()
        )
        self.message_user(request, f'{updated} verification(s) rejected.')
    reject_verification.short_description = "Reject selected verifications"
    
    def mark_pending(self, request, queryset):
        updated = queryset.update(status='pending_review')
        self.message_user(request, f'{updated} verification(s) marked as pending review.')
    mark_pending.short_description = "Mark as pending review"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'verified_by')


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    """
    Admin for User Activity model
    """
    list_display = ('user', 'activity_type', 'description', 'ip_address', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'description')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'activity_type', 'description', 'metadata')
        }),
        ('Request Information', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')