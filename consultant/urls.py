from django.urls import path
from . import views

app_name = 'consultant'

urlpatterns = [
    # Health check
    path('health/', views.health_check, name='health_check'),
    
    # Consultation endpoints
    path('consult/', views.consult_view, name='consult'),
    path('consult-detailed/', views.consult_detailed_view, name='consult_detailed'),
    
    # Conversation management
    path('conversations/', views.list_conversations, name='list_conversations'),
    path('conversations/<str:session_id>/', views.get_conversation, name='get_conversation'),
    path('conversations/<str:session_id>/delete/', views.delete_conversation, name='delete_conversation'),
    
    # Logs
    path('logs/', views.consultation_logs, name='consultation_logs'),
]