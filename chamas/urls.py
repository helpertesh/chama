from django.urls import path, include
from . import views

app_name = 'chamas'

urlpatterns = [
    # Chama Dashboard URLs
    path('', views.chama_dashboard, name='dashboard'),
    path('create/', views.create_chama, name='create_chama'),
    path('available/', views.available_chamas, name='available_chamas'),
    path('chama/<int:chama_id>/', views.chama_detail, name='chama_detail'),
    path('chama/<int:chama_id>/settings/', views.chama_settings, name='chama_settings'),
    
    # Member Management URLs
    path('chama/<int:chama_id>/join/', views.join_chama, name='join_chama'),
    path('chama/<int:chama_id>/members/', views.manage_members, name='manage_members'),
    path('chama/<int:chama_id>/approve/<int:membership_id>/', views.approve_member, name='approve_member'),
    path('chama/<int:chama_id>/invite/', views.invite_member, name='invite_member'),
    
    # Financial Management URLs
    path('chama/<int:chama_id>/add-contribution/', views.add_contribution, name='add_contribution'),
    path('chama/<int:chama_id>/apply-loan/', views.apply_loan, name='apply_loan'),
    path('loan/<int:loan_id>/approve/', views.approve_loan, name='approve_loan'),
    
    # API URLs
    path('api/dashboard/', views.api_chama_dashboard, name='api_dashboard'),
]
