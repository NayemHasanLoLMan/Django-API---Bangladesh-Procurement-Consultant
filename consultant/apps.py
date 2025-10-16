from django.apps import AppConfig


class ConsultantConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'consultant'
    
    def ready(self):
        # Import helpers to initialize the consultant on startup
        from . import helpers
        helpers.initialize_consultant()