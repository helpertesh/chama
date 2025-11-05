from django.urls import path, include
from . import views

app_name = 'training'

urlpatterns = [
    # User Training URLs
    path('', views.training_dashboard, name='dashboard'),
    path('categories/', views.training_categories, name='categories'),
    path('category/<int:category_id>/', views.category_modules, name='category_modules'),
    path('module/<int:module_id>/', views.module_detail, name='module_detail'),
    path('video/<int:video_id>/', views.video_player, name='video_player'),
    path('video/<int:video_id>/progress/', views.update_video_progress, name='update_video_progress'),
    path('certificates/', views.my_certificates, name='certificates'),
    path('search/', views.training_search, name='search'),
    
    # Admin URLs
    path('admin/', views.admin_training_dashboard, name='admin_dashboard'),
    path('admin/module/create/', views.admin_create_module, name='admin_create_module'),
    path('admin/module/<int:module_id>/', views.admin_module_detail, name='admin_module_detail'),
    path('admin/module/<int:module_id>/add-video/', views.admin_add_video, name='admin_add_video'),
    
    # API URLs
    path('api/dashboard/', views.api_training_dashboard, name='api_dashboard'),
]
