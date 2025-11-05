from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import TrainingCategory, TrainingModule, TrainingVideo, UserTrainingProgress


class TrainingCategoryForm(forms.ModelForm):
    """
    Form for creating and editing training categories
    """
    class Meta:
        model = TrainingCategory
        fields = ['name', 'description', 'icon', 'color', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Category name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Category description'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'fas fa-icon-name'
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-control',
                'type': 'color'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }


class TrainingModuleForm(forms.ModelForm):
    """
    Form for creating and editing training modules
    """
    class Meta:
        model = TrainingModule
        fields = [
            'title', 'description', 'category', 'difficulty', 'status',
            'thumbnail', 'estimated_duration', 'learning_objectives', 'prerequisites'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Module title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Module description'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'difficulty': forms.Select(attrs={
                'class': 'form-control'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'estimated_duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Duration in minutes',
                'min': '1'
            }),
            'learning_objectives': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'What will users learn from this module?'
            }),
            'prerequisites': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Prerequisites for this module'
            })
        }


class TrainingVideoForm(forms.ModelForm):
    """
    Form for creating and editing training videos
    """
    class Meta:
        model = TrainingVideo
        fields = [
            'title', 'description', 'module', 'order', 'video_file',
            'thumbnail', 'duration', 'transcript', 'notes'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Video title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Video description'
            }),
            'module': forms.Select(attrs={
                'class': 'form-control'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Order in module',
                'min': '1'
            }),
            'video_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'video/*'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Duration in seconds',
                'min': '1'
            }),
            'transcript': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Video transcript'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Additional notes'
            })
        }
    
    def clean_video_file(self):
        video_file = self.cleaned_data.get('video_file')
        if video_file:
            # Check file size (max 500MB)
            if video_file.size > 500 * 1024 * 1024:
                raise ValidationError(_("Video file size cannot exceed 500MB."))
            
            # Check file extension
            allowed_extensions = ['mp4', 'avi', 'mov', 'wmv', 'webm']
            file_extension = video_file.name.split('.')[-1].lower()
            if file_extension not in allowed_extensions:
                raise ValidationError(_("Only MP4, AVI, MOV, WMV, and WebM files are allowed."))
        
        return video_file


class VideoUploadForm(forms.Form):
    """
    Form for uploading a single video
    """
    module = forms.ModelChoiceField(
        queryset=TrainingModule.objects.filter(status='draft'),
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    video = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'video/*'
        }),
        help_text="Select a video file to upload"
    )
    
    def clean_video(self):
        video = self.cleaned_data.get('video')
        if video:
            # Check file size (max 500MB)
            if video.size > 500 * 1024 * 1024:
                raise ValidationError(_("Video file size cannot exceed 500MB."))
            
            # Check file extension
            allowed_extensions = ['mp4', 'avi', 'mov', 'wmv', 'webm']
            file_extension = video.name.split('.')[-1].lower()
            if file_extension not in allowed_extensions:
                raise ValidationError(_("Only MP4, AVI, MOV, WMV, and WebM files are allowed."))
        
        return video


class TrainingSearchForm(forms.Form):
    """
    Form for searching training content
    """
    SEARCH_CHOICES = [
        ('all', 'All Content'),
        ('modules', 'Modules Only'),
        ('videos', 'Videos Only'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('', 'All Levels'),
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search training content...'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=TrainingCategory.objects.filter(is_active=True),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    search_type = forms.ChoiceField(
        choices=SEARCH_CHOICES,
        initial='all',
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )


class TrainingProgressForm(forms.ModelForm):
    """
    Form for updating training progress
    """
    class Meta:
        model = UserTrainingProgress
        fields = ['status', 'current_position']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'current_position': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            })
        }
