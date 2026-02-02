from django.apps import AppConfig

class TheappConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "theapp"

    def ready(self):
        # Import models so Django registers them
        import theapp.agents.models  # noqa
