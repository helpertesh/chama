from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import (
    TrainingCategory, TrainingModule, TrainingVideo, 
    UserTrainingProgress, UserVideoProgress, TrainingCertificate
)


@admin.register(TrainingCategory)
class TrainingCategoryAdmin(admin.ModelAdmin):
    """
    Admin for Training Category model
    """
    list_display = ('name', 'description', 'icon', 'color_preview', 'module_count', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Category Information', {
            'fields': ('name', 'description', 'icon', 'color', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def color_preview(self, obj):
        if obj.color:
            return format_html(
                '<div style="width: 20px; height: 20px; background-color: {}; border-radius: 3px;"></div>',
                obj.color
            )
        return "No color"
    color_preview.short_description = "Color"
    
    def module_count(self, obj):
        return obj.modules.count()
    module_count.short_description = "Modules"


@admin.register(TrainingModule)
class TrainingModuleAdmin(admin.ModelAdmin):
    """
    Admin for Training Module model
    """
    list_display = ('title', 'category', 'difficulty', 'status', 'video_count', 'total_views', 'completion_rate', 'created_at')
    list_filter = ('status', 'difficulty', 'category', 'created_at')
    search_fields = ('title', 'description', 'learning_objectives')
    raw_id_fields = ('created_by',)
    readonly_fields = ('created_at', 'updated_at', 'published_at', 'total_views', 'total_completions', 'completion_rate')
    
    fieldsets = (
        ('Module Information', {
            'fields': ('title', 'description', 'category', 'difficulty', 'status')
        }),
        ('Media', {
            'fields': ('thumbnail',)
        }),
        ('Content', {
            'fields': ('estimated_duration', 'learning_objectives', 'prerequisites')
        }),
        ('Statistics', {
            'fields': ('total_views', 'total_completions', 'completion_rate'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['publish_modules', 'unpublish_modules']
    
    def video_count(self, obj):
        return obj.videos.count()
    video_count.short_description = "Videos"
    
    def completion_rate(self, obj):
        return f"{obj.completion_rate}%"
    completion_rate.short_description = "Completion Rate"
    
    def publish_modules(self, request, queryset):
        updated = queryset.update(status='published')
        self.message_user(request, f'{updated} module(s) published successfully.')
    publish_modules.short_description = "Publish selected modules"
    
    def unpublish_modules(self, request, queryset):
        updated = queryset.update(status='draft')
        self.message_user(request, f'{updated} module(s) unpublished.')
    unpublish_modules.short_description = "Unpublish selected modules"


@admin.register(TrainingVideo)
class TrainingVideoAdmin(admin.ModelAdmin):
    """
    Admin for Training Video model
    """
    list_display = ('title', 'module', 'order', 'status', 'duration_formatted', 'views', 'completion_rate', 'created_at')
    list_filter = ('status', 'module__category', 'created_at')
    search_fields = ('title', 'description', 'module__title')
    raw_id_fields = ('module',)
    readonly_fields = ('created_at', 'updated_at', 'views', 'completions', 'completion_rate', 'duration_formatted')
    
    fieldsets = (
        ('Video Information', {
            'fields': ('title', 'description', 'module', 'order', 'status')
        }),
        ('Video File', {
            'fields': ('video_file', 'thumbnail', 'duration', 'file_size', 'resolution')
        }),
        ('Content', {
            'fields': ('transcript', 'notes'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('views', 'completions', 'completion_rate'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def duration_formatted(self, obj):
        return obj.duration_formatted
    duration_formatted.short_description = "Duration"
    
    def completion_rate(self, obj):
        return f"{obj.completion_rate}%"
    completion_rate.short_description = "Completion Rate"


@admin.register(UserTrainingProgress)
class UserTrainingProgressAdmin(admin.ModelAdmin):
    """
    Admin for User Training Progress model
    """
    list_display = ('user', 'module', 'status', 'completion_percentage', 'current_video', 'last_accessed')
    list_filter = ('status', 'module__category', 'started_at', 'completed_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'module__title')
    raw_id_fields = ('user', 'module', 'current_video')
    readonly_fields = ('created_at', 'updated_at', 'last_accessed')
    
    fieldsets = (
        ('Progress Information', {
            'fields': ('user', 'module', 'status', 'current_video', 'current_position', 'completion_percentage')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'last_accessed', 'completed_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserVideoProgress)
class UserVideoProgressAdmin(admin.ModelAdmin):
    """
    Admin for User Video Progress model
    """
    list_display = ('user', 'video', 'is_completed', 'current_position', 'watch_time', 'last_watched')
    list_filter = ('is_completed', 'video__module__category', 'first_watched', 'completed_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'video__title')
    raw_id_fields = ('user', 'video')
    readonly_fields = ('first_watched', 'last_watched', 'completed_at')
    
    fieldsets = (
        ('Progress Information', {
            'fields': ('user', 'video', 'current_position', 'is_completed', 'watch_time')
        }),
        ('Timestamps', {
            'fields': ('first_watched', 'last_watched', 'completed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TrainingCertificate)
class TrainingCertificateAdmin(admin.ModelAdmin):
    """
    Admin for Training Certificate model
    """
    list_display = ('user', 'module', 'certificate_number', 'issued_at', 'valid_until', 'is_valid')
    list_filter = ('issued_at', 'valid_until', 'module__category')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'module__title', 'certificate_number')
    raw_id_fields = ('user', 'module', 'created_by')
    readonly_fields = ('issued_at', 'is_valid')
    
    fieldsets = (
        ('Certificate Information', {
            'fields': ('user', 'module', 'certificate_number', 'issued_at', 'valid_until', 'is_valid')
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )
    
    def is_valid(self, obj):
        return obj.is_valid
    is_valid.boolean = True
    is_valid.short_description = "Valid"