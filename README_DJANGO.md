# Django API - Bangladesh Procurement Consultant

Complete Django REST Framework API for the Bangladesh Procurement Consultant system.

## 🚀 Quick Start

### 1. Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
nano .env
```

### 3. Database Setup

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (for admin access)
python manage.py createsuperuser
```

### 4. Run Server

```bash
# Development server
python manage.py runserver

# Custom port
python manage.py runserver 8080

# Production with Gunicorn
gunicorn procurement_api.wsgi:application --bind 0.0.0.0:8000
```

## 📁 Project Structure

```
procurement_api/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── .env                          # Environment variables (not in repo)
├── db.sqlite3                    # SQLite database (auto-generated)
├── procurement_api/              # Main project directory
│   ├── __init__.py
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Main URL configuration
│   ├── wsgi.py                   # WSGI configuration
│   └── asgi.py                   # ASGI configuration
└── consultant/                   # Consultant app
    ├── __init__.py
    ├── apps.py                   # App configuration
    ├── models.py                 # Database models
    ├── views.py                  # API views
    ├── serializers.py            # DRF serializers
    ├── urls.py                   # App URL routing
    ├── helpers.py                # Consultant logic
    ├── admin.py                  # Admin configuration
    └── migrations/               # Database migrations
        └── __init__.py
```

## 📡 API Endpoints

### Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health/` | Health check |
| POST | `/api/consult/` | Get consultation |
| POST | `/api/consult-detailed/` | Get consultation with sources |
| GET | `/api/conversations/` | List all conversations |
| GET | `/api/conversations/{session_id}/` | Get specific conversation |
| DELETE | `/api/conversations/{session_id}/delete/` | Delete conversation |
| GET | `/api/logs/` | Get consultation logs |
| GET | `/swagger/` | API documentation (Swagger UI) |
| GET | `/redoc/` | API documentation (ReDoc) |
| GET | `/admin/` | Django admin panel |

## 💻 Usage Examples

### Python Client

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Simple consultation
response = requests.post(f"{BASE_URL}/consult/", json={
    "text_input": "I need to procure IT equipment worth 50 lakh taka. What method should I use?",
    "language": "english"
})

result = response.json()
print(result['response'])
print(f"Session ID: {result['session_id']}")

# Consultation with history
session_id = result['session_id']
response = requests.post(f"{BASE_URL}/consult/", json={
    "text_input": "What documents do I need?",
    "language": "english",
    "session_id": session_id
})

result = response.json()
print(result['response'])

# Get conversation history
response = requests.get(f"{BASE_URL}/conversations/{session_id}/")
conversation = response.json()
print(f"Messages: {conversation['message_count']}")
```

### cURL Examples

```bash
# Health check
curl http://localhost:8000/api/health/

# Simple consultation
curl -X POST http://localhost:8000/api/consult/ \
  -H "Content-Type: application/json" \
  -d '{
    "text_input": "What is the threshold for open tendering?",
    "language": "english"
  }'

# Detailed consultation
curl -X POST http://localhost:8000/api/consult-detailed/ \
  -H "Content-Type: application/json" \
  -d '{
    "text_input": "I need to procure IT equipment worth 50 lakh taka.",
    "language": "english"
  }'

# Get conversation
curl http://localhost:8000/api/conversations/{session_id}/

# Delete conversation
curl -X DELETE http://localhost:8000/api/conversations/{session_id}/delete/
```

## 🗄️ Database Models

### Conversation
- `session_id`: Unique conversation identifier
- `language`: English or Bangla
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

### Message
- `conversation`: Foreign key to Conversation
- `role`: user or assistant
- `content`: Message text
- `timestamp`: Creation time

### ConsultationLog
- `query`: User question
- `language`: Query language
- `response`: AI response
- `sources_count`: Number of sources used
- `response_time`: Processing time
- `ip_address`: Client IP
- `created_at`: Log timestamp

## 🔒 Authentication (Optional)

To enable API key authentication:

1. Set `API_KEY` in `.env`:
```env
API_KEY=your-secret-api-key-here
```

2. The decorators in views are commented out by default. Uncomment to enable.

3. Use the API key in requests:
```bash
curl -X POST http://localhost:8000/api/consult/ \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-api-key-here" \
  -d '{"text_input": "Your question", "language": "english"}'
```

## 📊 Admin Panel

Access the Django admin at: `http://localhost:8000/admin/`

Features:
- View all conversations
- Browse messages
- Monitor consultation logs
- User management

## 🚀 Production Deployment

### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with workers
gunicorn procurement_api.wsgi:application \
  --workers 4 \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput
RUN python manage.py migrate

EXPOSE 8000

CMD ["gunicorn", "procurement_api.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
```

Build and run:
```bash
docker build -t procurement-api .
docker run -p 8000:8000 --env-file .env procurement-api
```

## 🔧 Configuration

Key settings in `settings.py`:

```python
# CORS Settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
]

# Rate Limiting
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day'
    }
}

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

## 📝 Development Commands

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run tests
python manage.py test

# Shell
python manage.py shell
```

## 🐛 Troubleshooting

### Common Issues

1. **ModuleNotFoundError: No module named 'consultant'**
   - Ensure you're in the project root directory
   - Check INSTALLED_APPS in settings.py

2. **Pinecone connection error**
   - Verify PINECONE_API_KEY in .env
   - Check index name matches your Pinecone index

3. **OpenAI API error**
   - Verify OPENAI_API_KEY in .env
   - Check API quota and billing

4. **Port already in use**
   ```bash
   # Kill process on port 8000
   kill -9 $(lsof -t -i:8000)
   ```

## 📄 License

Licensed under the Apache 2.0

## 👥 Contributors

Hasan Mahmood