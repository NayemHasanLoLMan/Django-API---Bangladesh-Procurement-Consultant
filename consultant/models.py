from django.db import models
from django.contrib.auth.models import User


class Conversation(models.Model):
    """Store conversation sessions"""
    session_id = models.CharField(max_length=255, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    language = models.CharField(max_length=10, choices=[('english', 'English'), ('bangla', 'Bangla')], default='english')
    
    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
    
    def __str__(self):
        return f"Conversation {self.session_id} - {self.created_at}"


class Message(models.Model):
    """Store individual messages in a conversation"""
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=[('user', 'User'), ('assistant', 'Assistant')])
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


class ConsultationLog(models.Model):
    """Log all consultation requests for analytics"""
    query = models.TextField()
    language = models.CharField(max_length=10)
    response = models.TextField()
    sources_count = models.IntegerField(default=0)
    response_time = models.FloatField(help_text="Response time in seconds")
    created_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Consultation Log'
        verbose_name_plural = 'Consultation Logs'
    
    def __str__(self):
        return f"{self.query[:50]}... - {self.created_at}"