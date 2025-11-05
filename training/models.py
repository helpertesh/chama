from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
from django.utils import timezone

User = get_user_model()


def training_video_upload_path(instance, filename):
    """Generate upload path for training videos"""
    if hasattr(instance, 'module') and instance.module:
        return f'training_videos/{instance.module.category.name}/{filename}'
    elif hasattr(instance, 'category') and instance.category:
        return f'training_videos/{instance.category.name}/{filename}'
    else:
        return f'training_videos/uncategorized/{filename}'


def training_thumbnail_upload_path(instance, filename):
    """Generate upload path for training thumbnails"""
    if hasattr(instance, 'module') and instance.module:
        return f'training_thumbnails/{instance.module.category.name}/{filename}'
    elif hasattr(instance, 'category') and instance.category:
        return f'training_thumbnails/{instance.category.name}/{filename}'
    else:
        return f'training_thumbnails/uncategorized/{filename}'


class TrainingCategory(models.Model):
    """
    Categories for organizing training content
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True, help_text="FontAwesome icon class")
    color = models.CharField(max_length=7, default='#768cba', help_text="Hex color code")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Training Category'
        verbose_name_plural = 'Training Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class TrainingModule(models.Model):
    """
    Training modules containing multiple videos
    """
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(TrainingCategory, on_delete=models.CASCADE, related_name='modules')
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='beginner')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Media
    thumbnail = models.ImageField(
        upload_to=training_thumbnail_upload_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        help_text="Module thumbnail image"
    )
    
    # Content
    estimated_duration = models.PositiveIntegerField(help_text="Estimated duration in minutes")
    learning_objectives = models.TextField(help_text="What users will learn")
    prerequisites = models.TextField(blank=True, null=True, help_text="Prerequisites for this module")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_modules')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)
    
    # Statistics
    total_views = models.PositiveIntegerField(default=0)
    total_completions = models.PositiveIntegerField(default=0)
    
    class Meta:
        verbose_name = 'Training Module'
        verbose_name_plural = 'Training Modules'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    @property
    def completion_rate(self):
        """Calculate completion rate percentage"""
        if self.total_views == 0:
            return 0
        return round((self.total_completions / self.total_views) * 100, 2)
    
    @property
    def total_videos(self):
        """Get total number of videos in this module"""
        return self.videos.count()
    
    def publish(self):
        """Publish the module"""
        self.status = 'published'
        self.published_at = timezone.now()
        self.save()


class TrainingVideo(models.Model):
    """
    Individual training videos within modules
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('processing', 'Processing'),
        ('failed', 'Processing Failed'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    module = models.ForeignKey(TrainingModule, on_delete=models.CASCADE, related_name='videos')
    order = models.PositiveIntegerField(default=0, help_text="Order within the module")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Video file
    video_file = models.FileField(
        upload_to=training_video_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'avi', 'mov', 'wmv', 'webm'])],
        help_text="Video file (MP4, AVI, MOV, WMV, WebM)"
    )
    
    # Video metadata
    duration = models.PositiveIntegerField(help_text="Duration in seconds")
    file_size = models.PositiveBigIntegerField(help_text="File size in bytes")
    resolution = models.CharField(max_length=20, blank=True, null=True, help_text="e.g., 1920x1080")
    
    # Thumbnail
    thumbnail = models.ImageField(
        upload_to=training_thumbnail_upload_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])],
        help_text="Video thumbnail"
    )
    
    # Content
    transcript = models.TextField(blank=True, null=True, help_text="Video transcript")
    notes = models.TextField(blank=True, null=True, help_text="Additional notes")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Statistics
    views = models.PositiveIntegerField(default=0)
    completions = models.PositiveIntegerField(default=0)
    
    class Meta:
        verbose_name = 'Training Video'
        verbose_name_plural = 'Training Videos'
        ordering = ['module', 'order']
        unique_together = ['module', 'order']
    
    def __str__(self):
        return f"{self.module.title} - {self.title}"
    
    @property
    def completion_rate(self):
        """Calculate completion rate percentage"""
        if self.views == 0:
            return 0
        return round((self.completions / self.views) * 100, 2)
    
    @property
    def duration_formatted(self):
        """Return formatted duration"""
        minutes, seconds = divmod(self.duration, 60)
        return f"{minutes}:{seconds:02d}"


class UserTrainingProgress(models.Model):
    """
    Track user progress through training modules
    """
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='training_progress')
    module = models.ForeignKey(TrainingModule, on_delete=models.CASCADE, related_name='user_progress')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    # Progress tracking
    current_video = models.ForeignKey(TrainingVideo, on_delete=models.SET_NULL, null=True, blank=True)
    current_position = models.PositiveIntegerField(default=0, help_text="Current position in seconds")
    completion_percentage = models.FloatField(default=0.0, help_text="Overall completion percentage")
    
    # Timestamps
    started_at = models.DateTimeField(blank=True, null=True)
    last_accessed = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Training Progress'
        verbose_name_plural = 'User Training Progress'
        unique_together = ['user', 'module']
        ordering = ['-last_accessed']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.module.title} ({self.status})"
    
    def update_progress(self, video, position):
        """Update user progress"""
        self.current_video = video
        self.current_position = position
        self.last_accessed = timezone.now()
        
        if self.status == 'not_started':
            self.status = 'in_progress'
            self.started_at = timezone.now()
        
        # Calculate completion percentage
        total_videos = self.module.videos.count()
        if total_videos > 0:
            completed_videos = self.module.videos.filter(
                order__lt=video.order
            ).count()
            self.completion_percentage = (completed_videos / total_videos) * 100
            
            # Check if module is completed
            if completed_videos >= total_videos:
                self.status = 'completed'
                self.completed_at = timezone.now()
                self.completion_percentage = 100.0
        
        self.save()


class UserVideoProgress(models.Model):
    """
    Track user progress for individual videos
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='video_progress')
    video = models.ForeignKey(TrainingVideo, on_delete=models.CASCADE, related_name='user_progress')
    
    # Progress tracking
    current_position = models.PositiveIntegerField(default=0, help_text="Current position in seconds")
    is_completed = models.BooleanField(default=False)
    watch_time = models.PositiveIntegerField(default=0, help_text="Total watch time in seconds")
    
    # Timestamps
    first_watched = models.DateTimeField(auto_now_add=True)
    last_watched = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'User Video Progress'
        verbose_name_plural = 'User Video Progress'
        unique_together = ['user', 'video']
        ordering = ['-last_watched']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.video.title}"
    
    def mark_completed(self):
        """Mark video as completed"""
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save()


class TrainingCertificate(models.Model):
    """
    Certificates issued for completed training modules
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    module = models.ForeignKey(TrainingModule, on_delete=models.CASCADE, related_name='certificates')
    
    # Certificate details
    certificate_number = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    valid_until = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issued_certificates')
    
    class Meta:
        verbose_name = 'Training Certificate'
        verbose_name_plural = 'Training Certificates'
        unique_together = ['user', 'module']
        ordering = ['-issued_at']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.module.title} Certificate"
    
    @property
    def is_valid(self):
        """Check if certificate is still valid"""
        if not self.valid_until:
            return True
        return timezone.now() <= self.valid_until