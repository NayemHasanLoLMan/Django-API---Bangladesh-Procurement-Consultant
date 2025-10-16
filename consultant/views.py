from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import time
import uuid

from .serializers import (
    ConsultationRequestSerializer,
    ConsultationResponseSerializer,
    DetailedConsultationResponseSerializer,
    ConversationSerializer,
    MessageSerializer,
    ConsultationLogSerializer
)
from .models import Conversation, Message, ConsultationLog
from .helpers import get_consultant, get_client_ip


def check_api_key(request):
    """Check if API key is valid (if enabled)"""
    if settings.API_KEY:
        provided_key = request.META.get(settings.API_KEY_HEADER)
        if provided_key != settings.API_KEY:
            return False
    return True


@swagger_auto_schema(
    method='get',
    operation_description="Health check endpoint to verify API status",
    responses={
        200: openapi.Response(
            description="API is healthy",
            examples={
                "application/json": {
                    "status": "healthy",
                    "timestamp": 1234567890.123,
                    "services": {
                        "openai": "connected",
                        "pinecone": "connected"
                    }
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint"""
    try:
        consultant = get_consultant()
        stats = consultant.index.describe_index_stats()
        pinecone_status = 'connected'
    except:
        pinecone_status = 'disconnected'
    
    return Response({
        'status': 'healthy',
        'timestamp': time.time(),
        'services': {
            'openai': 'connected' if settings.OPENAI_API_KEY else 'not configured',
            'pinecone': pinecone_status
        }
    })


@swagger_auto_schema(
    method='post',
    operation_description="Get procurement consultation without detailed sources",
    request_body=ConsultationRequestSerializer,
    responses={
        200: ConsultationResponseSerializer,
        400: "Bad Request",
        401: "Unauthorized",
        500: "Internal Server Error"
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def consult_view(request):
    """Get consultation without detailed sources"""
    # Check API key if enabled
    if not check_api_key(request):
        return Response({
            'success': False,
            'error': 'Invalid or missing API key'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Validate request data
    serializer = ConsultationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    text_input = validated_data['text_input']
    language = validated_data.get('language', 'english')
    conversation_history = validated_data.get('conversation_history', None)
    session_id = validated_data.get('session_id', None)
    
    try:
        # Get consultant
        consultant = get_consultant()
        
        # Get consultation
        start_time = time.time()
        result = consultant.consult_with_details(text_input, language, conversation_history)
        response_time = time.time() - start_time
        
        # Handle session tracking
        if session_id:
            conversation, created = Conversation.objects.get_or_create(
                session_id=session_id,
                defaults={'language': language}
            )
            
            # Save user message
            Message.objects.create(
                conversation=conversation,
                role='user',
                content=text_input
            )
            
            # Save assistant message
            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['answer']
            )
        else:
            session_id = str(uuid.uuid4())
            conversation = Conversation.objects.create(
                session_id=session_id,
                language=language
            )
            Message.objects.create(conversation=conversation, role='user', content=text_input)
            Message.objects.create(conversation=conversation, role='assistant', content=result['answer'])
        
        # Log consultation
        ConsultationLog.objects.create(
            query=text_input,
            language=language,
            response=result['answer'],
            sources_count=result['total_sources_used'],
            response_time=response_time,
            ip_address=get_client_ip(request)
        )
        
        return Response({
            'success': True,
            'response': result['answer'],
            'language': language,
            'session_id': session_id,
            'timestamp': time.time()
        })
    
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@swagger_auto_schema(
    method='post',
    operation_description="Get detailed procurement consultation with source documents",
    request_body=ConsultationRequestSerializer,
    responses={
        200: DetailedConsultationResponseSerializer,
        400: "Bad Request",
        401: "Unauthorized",
        500: "Internal Server Error"
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def consult_detailed_view(request):
    """Get consultation with detailed sources"""
    # Check API key if enabled
    if not check_api_key(request):
        return Response({
            'success': False,
            'error': 'Invalid or missing API key'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Validate request data
    serializer = ConsultationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    text_input = validated_data['text_input']
    language = validated_data.get('language', 'english')
    conversation_history = validated_data.get('conversation_history', None)
    session_id = validated_data.get('session_id', None)
    
    try:
        # Get consultant
        consultant = get_consultant()
        
        # Get consultation with details
        start_time = time.time()
        result = consultant.consult_with_details(text_input, language, conversation_history)
        response_time = time.time() - start_time
        
        # Handle session tracking
        if session_id:
            conversation, created = Conversation.objects.get_or_create(
                session_id=session_id,
                defaults={'language': language}
            )
            
            # Save user message
            Message.objects.create(
                conversation=conversation,
                role='user',
                content=text_input
            )
            
            # Save assistant message
            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['answer']
            )
        else:
            session_id = str(uuid.uuid4())
            conversation = Conversation.objects.create(
                session_id=session_id,
                language=language
            )
            Message.objects.create(conversation=conversation, role='user', content=text_input)
            Message.objects.create(conversation=conversation, role='assistant', content=result['answer'])
        
        # Log consultation
        ConsultationLog.objects.create(
            query=text_input,
            language=language,
            response=result['answer'],
            sources_count=result['total_sources_used'],
            response_time=response_time,
            ip_address=get_client_ip(request)
        )
        
        return Response({
            'success': True,
            'response': result['answer'],
            'sources': result['sources'],
            'total_sources_used': result['total_sources_used'],
            'language': language,
            'session_id': session_id,
            'timestamp': time.time()
        })
    
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@swagger_auto_schema(
    method='get',
    operation_description="Get conversation history by session ID",
    manual_parameters=[
        openapi.Parameter('session_id', openapi.IN_PATH, description="Session ID", type=openapi.TYPE_STRING)
    ],
    responses={
        200: ConversationSerializer,
        404: "Not Found"
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def get_conversation(request, session_id):
    """Get conversation history"""
    try:
        conversation = Conversation.objects.get(session_id=session_id)
        serializer = ConversationSerializer(conversation)
        return Response(serializer.data)
    except Conversation.DoesNotExist:
        return Response({
            'error': 'Conversation not found'
        }, status=status.HTTP_404_NOT_FOUND)


@swagger_auto_schema(
    method='delete',
    operation_description="Delete conversation by session ID",
    manual_parameters=[
        openapi.Parameter('session_id', openapi.IN_PATH, description="Session ID", type=openapi.TYPE_STRING)
    ],
    responses={
        200: "Conversation deleted successfully",
        404: "Not Found"
    }
)
@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_conversation(request, session_id):
    """Delete conversation"""
    try:
        conversation = Conversation.objects.get(session_id=session_id)
        conversation.delete()
        return Response({
            'success': True,
            'message': 'Conversation deleted successfully'
        })
    except Conversation.DoesNotExist:
        return Response({
            'error': 'Conversation not found'
        }, status=status.HTTP_404_NOT_FOUND)


@swagger_auto_schema(
    method='get',
    operation_description="Get all conversations",
    responses={
        200: ConversationSerializer(many=True)
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def list_conversations(request):
    """List all conversations"""
    conversations = Conversation.objects.all()[:50]  # Limit to 50 most recent
    serializer = ConversationSerializer(conversations, many=True)
    return Response(serializer.data)


@swagger_auto_schema(
    method='get',
    operation_description="Get consultation logs",
    responses={
        200: ConsultationLogSerializer(many=True)
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def consultation_logs(request):
    """Get consultation logs"""
    logs = ConsultationLog.objects.all()[:100]  # Limit to 100 most recent
    serializer = ConsultationLogSerializer(logs, many=True)
    return Response(serializer.data)