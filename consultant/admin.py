from django.contrib import admin
from .models import Conversation, Message, ConsultationLog


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'language', 'message_count', 'created_at', 'updated_at']
    list_filter = ['language', 'created_at']
    search_fields = ['session_id']
    readonly_fields = ['created_at', 'updated_at']
    
    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Messages'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'role', 'content_preview', 'timestamp']
    list_filter = ['role', 'timestamp']
    search_fields = ['content']
    readonly_fields = ['timestamp']
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'


@admin.register(ConsultationLog)
class ConsultationLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'query_preview', 'language', 'sources_count', 'response_time', 'created_at', 'ip_address']
    list_filter = ['language', 'created_at']
    search_fields = ['query', 'response']
    readonly_fields = ['created_at']
    
    def query_preview(self, obj):
        return obj.query[:100] + '...' if len(obj.query) > 100 else obj.query
    query_preview.short_description = 'Query'