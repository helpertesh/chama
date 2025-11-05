from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.utils.decorators import method_decorator
from django.views.generic import View
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import json
import os

from .models import (
    TrainingCategory, TrainingModule, TrainingVideo, 
    UserTrainingProgress, UserVideoProgress, TrainingCertificate
)
from .forms import (
    TrainingCategoryForm, TrainingModuleForm, TrainingVideoForm,
    VideoUploadForm, TrainingSearchForm, TrainingProgressForm
)
from accounts.models import UserActivity


def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_user_activity(user, activity_type, description, metadata=None, request=None):
    """Log user activity"""
    UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        description=description,
        metadata=metadata or {},
        ip_address=get_client_ip(request) if request else None,
        user_agent=request.META.get('HTTP_USER_AGENT') if request else None
    )


@login_required
def training_dashboard(request):
    """
    Main training dashboard for users
    """
    user = request.user
    
    # Get user's progress
    user_progress = UserTrainingProgress.objects.filter(user=user).select_related('module')
    
    # Get recommended modules based on user role
    if user.role == 'member':
        recommended_modules = TrainingModule.objects.filter(
            status='published',
            category__name__icontains='member'
        ).order_by('-total_views')[:6]
    elif user.role == 'treasurer':
        recommended_modules = TrainingModule.objects.filter(
            status='published',
            category__name__icontains='treasurer'
        ).order_by('-total_views')[:6]
    else:
        recommended_modules = TrainingModule.objects.filter(
            status='published'
        ).order_by('-total_views')[:6]
    
    # Get categories
    categories = TrainingCategory.objects.filter(is_active=True)
    
    # Get recent activity
    recent_activities = UserActivity.objects.filter(
        user=user,
        activity_type__in=['training_watch', 'training_complete']
    ).order_by('-created_at')[:5]
    
    # Statistics
    stats = {
        'total_modules': TrainingModule.objects.filter(status='published').count(),
        'completed_modules': user_progress.filter(status='completed').count(),
        'in_progress_modules': user_progress.filter(status='in_progress').count(),
        'total_watch_time': sum(progress.watch_time for progress in UserVideoProgress.objects.filter(user=user)),
        'certificates_earned': TrainingCertificate.objects.filter(user=user).count(),
    }
    
    context = {
        'user': user,
        'user_progress': user_progress,
        'recommended_modules': recommended_modules,
        'categories': categories,
        'recent_activities': recent_activities,
        'stats': stats,
    }
    
    # Log activity
    log_user_activity(
        user, 'training_watch', 'Accessed training dashboard',
        {'dashboard_type': 'main'}, request
    )
    
    return render(request, 'training/dashboard.html', context)


@login_required
def training_categories(request):
    """
    View all training categories
    """
    categories = TrainingCategory.objects.filter(is_active=True).annotate(
        module_count=Count('modules', filter=Q(modules__status='published'))
    ).order_by('name')
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'training/categories.html', context)


@login_required
def category_modules(request, category_id):
    """
    View modules in a specific category
    """
    category = get_object_or_404(TrainingCategory, id=category_id, is_active=True)
    modules = TrainingModule.objects.filter(
        category=category,
        status='published'
    ).annotate(
        video_count=Count('videos')
    ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(modules, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,
        'modules': page_obj,
    }
    
    return render(request, 'training/category_modules.html', context)


@login_required
def module_detail(request, module_id):
    """
    View module details and videos
    """
    module = get_object_or_404(TrainingModule, id=module_id, status='published')
    videos = module.videos.filter(status='published').order_by('order')
    
    # Get user progress
    user_progress = UserTrainingProgress.objects.filter(
        user=request.user,
        module=module
    ).first()
    
    if not user_progress:
        user_progress = UserTrainingProgress.objects.create(
            user=request.user,
            module=module,
            status='not_started'
        )
    
    # Get user's video progress
    video_progress = {}
    for video in videos:
        progress = UserVideoProgress.objects.filter(
            user=request.user,
            video=video
        ).first()
        video_progress[video.id] = progress
    
    context = {
        'module': module,
        'videos': videos,
        'user_progress': user_progress,
        'video_progress': video_progress,
    }
    
    # Log activity
    log_user_activity(
        request.user, 'training_watch', f'Viewed module: {module.title}',
        {'module_id': module.id}, request
    )
    
    return render(request, 'training/module_detail.html', context)


@login_required
def video_player(request, video_id):
    """
    Video player page
    """
    video = get_object_or_404(TrainingVideo, id=video_id, status='published')
    module = video.module
    
    # Get user progress
    user_progress = UserTrainingProgress.objects.filter(
        user=request.user,
        module=module
    ).first()
    
    video_progress = UserVideoProgress.objects.filter(
        user=request.user,
        video=video
    ).first()
    
    if not video_progress:
        video_progress = UserVideoProgress.objects.create(
            user=request.user,
            video=video
        )
    
    # Get next and previous videos
    all_videos = module.videos.filter(status='published').order_by('order')
    current_index = list(all_videos).index(video)
    
    next_video = all_videos[current_index + 1] if current_index < len(all_videos) - 1 else None
    prev_video = all_videos[current_index - 1] if current_index > 0 else None
    
    context = {
        'video': video,
        'module': module,
        'user_progress': user_progress,
        'video_progress': video_progress,
        'next_video': next_video,
        'prev_video': prev_video,
        'all_videos': all_videos,
    }
    
    # Log activity
    log_user_activity(
        request.user, 'training_watch', f'Started watching video: {video.title}',
        {'video_id': video.id, 'module_id': module.id}, request
    )
    
    return render(request, 'training/video_player.html', context)


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def update_video_progress(request, video_id):
    """
    Update video progress via AJAX
    """
    try:
        video = get_object_or_404(TrainingVideo, id=video_id)
        data = json.loads(request.body)
        
        current_position = int(data.get('current_position', 0))
        duration = int(data.get('duration', 0))
        
        # Update video progress
        video_progress, created = UserVideoProgress.objects.get_or_create(
            user=request.user,
            video=video
        )
        
        video_progress.current_position = current_position
        video_progress.watch_time += 5  # Assume 5 seconds of watch time per update
        
        # Check if video is completed (watched 90% or more)
        if duration > 0 and (current_position / duration) >= 0.9:
            video_progress.is_completed = True
            video_progress.completed_at = timezone.now()
            
            # Update module progress
            module_progress = UserTrainingProgress.objects.filter(
                user=request.user,
                module=video.module
            ).first()
            
            if module_progress:
                module_progress.update_progress(video, current_position)
                
                # Check if module is completed
                if module_progress.status == 'completed':
                    # Create certificate
                    certificate, created = TrainingCertificate.objects.get_or_create(
                        user=request.user,
                        module=video.module,
                        defaults={
                            'certificate_number': f"CERT-{request.user.id}-{video.module.id}-{timezone.now().strftime('%Y%m%d')}",
                            'created_by': request.user
                        }
                    )
                    
                    # Log completion
                    log_user_activity(
                        request.user, 'training_complete', f'Completed module: {video.module.title}',
                        {'module_id': video.module.id, 'certificate_id': certificate.id}, request
                    )
        
        video_progress.save()
        
        return JsonResponse({
            'success': True,
            'current_position': current_position,
            'is_completed': video_progress.is_completed
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
def my_certificates(request):
    """
    View user's certificates
    """
    certificates = TrainingCertificate.objects.filter(user=request.user).order_by('-issued_at')
    
    context = {
        'certificates': certificates,
    }
    
    return render(request, 'training/certificates.html', context)


@login_required
def training_search(request):
    """
    Search training content
    """
    form = TrainingSearchForm(request.GET)
    results = []
    
    if form.is_valid():
        query = form.cleaned_data.get('query', '')
        category = form.cleaned_data.get('category')
        difficulty = form.cleaned_data.get('difficulty')
        search_type = form.cleaned_data.get('search_type', 'all')
        
        if query or category or difficulty:
            if search_type in ['all', 'modules']:
                modules = TrainingModule.objects.filter(status='published')
                
                if query:
                    modules = modules.filter(
                        Q(title__icontains=query) | Q(description__icontains=query)
                    )
                
                if category:
                    modules = modules.filter(category=category)
                
                if difficulty:
                    modules = modules.filter(difficulty=difficulty)
                
                results.extend(modules)
            
            if search_type in ['all', 'videos']:
                videos = TrainingVideo.objects.filter(status='published')
                
                if query:
                    videos = videos.filter(
                        Q(title__icontains=query) | Q(description__icontains=query)
                    )
                
                if category:
                    videos = videos.filter(module__category=category)
                
                if difficulty:
                    videos = videos.filter(module__difficulty=difficulty)
                
                results.extend(videos)
    
    context = {
        'form': form,
        'results': results,
        'query': request.GET.get('query', ''),
    }
    
    return render(request, 'training/search.html', context)


# Admin Views
@staff_member_required
def admin_training_dashboard(request):
    """
    Admin dashboard for training management
    """
    # Statistics
    stats = {
        'total_modules': TrainingModule.objects.count(),
        'published_modules': TrainingModule.objects.filter(status='published').count(),
        'total_videos': TrainingVideo.objects.count(),
        'total_categories': TrainingCategory.objects.count(),
        'total_enrollments': UserTrainingProgress.objects.count(),
        'total_completions': UserTrainingProgress.objects.filter(status='completed').count(),
    }
    
    # Recent modules
    recent_modules = TrainingModule.objects.order_by('-created_at')[:5]
    
    # Popular modules
    popular_modules = TrainingModule.objects.filter(
        status='published'
    ).order_by('-total_views')[:5]
    
    context = {
        'stats': stats,
        'recent_modules': recent_modules,
        'popular_modules': popular_modules,
    }
    
    return render(request, 'training/admin/dashboard.html', context)


@staff_member_required
def admin_create_module(request):
    """
    Create new training module
    """
    if request.method == 'POST':
        form = TrainingModuleForm(request.POST, request.FILES)
        if form.is_valid():
            module = form.save(commit=False)
            module.created_by = request.user
            module.save()
            
            messages.success(request, 'Training module created successfully!')
            return redirect('training:admin_module_detail', module.id)
    else:
        form = TrainingModuleForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'training/admin/create_module.html', context)


@staff_member_required
def admin_module_detail(request, module_id):
    """
    Admin view of module details
    """
    module = get_object_or_404(TrainingModule, id=module_id)
    videos = module.videos.order_by('order')
    
    context = {
        'module': module,
        'videos': videos,
    }
    
    return render(request, 'training/admin/module_detail.html', context)


@staff_member_required
def admin_add_video(request, module_id):
    """
    Add video to module
    """
    module = get_object_or_404(TrainingModule, id=module_id)
    
    if request.method == 'POST':
        form = TrainingVideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.module = module
            video.save()
            
            messages.success(request, 'Video added successfully!')
            return redirect('training:admin_module_detail', module.id)
    else:
        form = TrainingVideoForm(initial={'module': module})
    
    context = {
        'form': form,
        'module': module,
    }
    
    return render(request, 'training/admin/add_video.html', context)


# API Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_training_dashboard(request):
    """
    API endpoint for training dashboard data
    """
    try:
        user = request.user
        
        # Get user progress
        user_progress = UserTrainingProgress.objects.filter(user=user)
        
        # Get recommended modules
        recommended_modules = TrainingModule.objects.filter(
            status='published'
        ).order_by('-total_views')[:6]
        
        # Statistics
        stats = {
            'total_modules': TrainingModule.objects.filter(status='published').count(),
            'completed_modules': user_progress.filter(status='completed').count(),
            'in_progress_modules': user_progress.filter(status='in_progress').count(),
            'certificates_earned': TrainingCertificate.objects.filter(user=user).count(),
        }
        
        return Response({
            'success': True,
            'stats': stats,
            'recommended_modules': [
                {
                    'id': module.id,
                    'title': module.title,
                    'description': module.description,
                    'category': module.category.name,
                    'difficulty': module.difficulty,
                    'estimated_duration': module.estimated_duration,
                    'thumbnail_url': module.thumbnail.url if module.thumbnail else None,
                    'total_videos': module.videos.count(),
                }
                for module in recommended_modules
            ]
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)