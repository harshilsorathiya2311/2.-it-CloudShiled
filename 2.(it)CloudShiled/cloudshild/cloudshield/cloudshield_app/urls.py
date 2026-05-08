from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload/', views.upload_file, name='upload_file'),
    path('upload-success/', views.upload_success, name='upload_success'),
    path('download/<str:filename>/', views.download_file, name='download_file'),
    path('delete/<int:file_id>/', views.delete_file, name='delete_file'),
    path('download/<path:filename>/', views.download_file, name='download_file'),
    path('delete-log/<int:log_id>/', views.delete_log, name='delete_log'),
    path('clear-logs/', views.clear_logs, name='clear_logs'),
]