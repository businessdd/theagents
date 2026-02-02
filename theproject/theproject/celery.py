import os
from celery import Celery

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "theproject.settings"
)

app = Celery("theproject")

app.config_from_object("django.conf:settings", namespace="CELERY")

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

# Autodiscover tasks from all Django apps
app.autodiscover_tasks()
