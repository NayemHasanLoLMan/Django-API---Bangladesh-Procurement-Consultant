from rest_framework import serializers
from .models import Conversation, Message, ConsultationLog


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for conversation messages"""
    class Meta:
        model = Message
        fields = ['id', 'role', 'content', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for conversations"""
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = ['id', 'session_id', 'language', 'created_at', 'updated_at', 'messages', 'message_count']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_message_count(self, obj):
        return obj.messages.count()


class ConsultationRequestSerializer(serializers.Serializer):
    """Serializer for consultation requests"""
    text_input = serializers.CharField(required=True, help_text="User's question or problem")
    language = serializers.ChoiceField(
        choices=['english', 'bangla'],
        default='english',
        help_text="Response language"
    )
    conversation_history = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        allow_null=True,
        help_text="Previous conversation messages"
    )
    session_id = serializers.CharField(
        required=False,
        allow_null=True,
        help_text="Session ID for conversation tracking"
    )
    
    def validate_conversation_history(self, value):
        """Validate conversation history format"""
        if value:
            for msg in value:
                if 'role' not in msg or 'content' not in msg:
                    raise serializers.ValidationError(
                        "Each message must have 'role' and 'content' fields"
                    )
                if msg['role'] not in ['user', 'assistant']:
                    raise serializers.ValidationError(
                        "Role must be either 'user' or 'assistant'"
                    )
        return value


class ConsultationResponseSerializer(serializers.Serializer):
    """Serializer for consultation responses"""
    success = serializers.BooleanField()
    response = serializers.CharField()
    language = serializers.CharField()
    timestamp = serializers.FloatField()
    session_id = serializers.CharField(required=False)


class DetailedConsultationResponseSerializer(serializers.Serializer):
    """Serializer for detailed consultation responses with sources"""
    success = serializers.BooleanField()
    response = serializers.CharField()
    sources = serializers.ListField(child=serializers.DictField())
    total_sources_used = serializers.IntegerField()
    language = serializers.CharField()
    timestamp = serializers.FloatField()
    session_id = serializers.CharField(required=False)


class ConsultationLogSerializer(serializers.ModelSerializer):
    """Serializer for consultation logs"""
    class Meta:
        model = ConsultationLog
        fields = ['id', 'query', 'language', 'response', 'sources_count', 'response_time', 'created_at', 'ip_address']
        read_only_fields = ['id', 'created_at']