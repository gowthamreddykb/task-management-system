"""
Root WSGI entrypoint for Render and Gunicorn deployments.
Allows running `gunicorn app:app --bind 0.0.0.0:$PORT` from the repository root
while delegating to the Django application inside `TaskFlow/`.
"""
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
TASKFLOW_DIR = ROOT_DIR / 'TaskFlow'

if str(TASKFLOW_DIR) not in sys.path:
    sys.path.insert(0, str(TASKFLOW_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
from django.core.wsgi import get_wsgi_application

django.setup()


def _bootstrap_production_state():
    """
    Ensure database migrations, initial demo data, and static files exist
    even if Render runs only `pip install -r requirements.txt` as buildCommand.
    """
    from django.conf import settings
    from django.core.management import call_command
    from django.db.utils import OperationalError, ProgrammingError

    try:
        from django.contrib.auth.models import User
        from tasks.models import Task
        from categories.models import Category

        # Check if core tables exist; if not, run migrations
        try:
            User.objects.exists()
            Task.objects.exists()
            Category.objects.exists()
        except (OperationalError, ProgrammingError):
            call_command('migrate', interactive=False, verbosity=0)

        # Seed rich demo data if workspace is missing demo user, tasks, or categories
        if (
            not User.objects.filter(username='demo').exists()
            or Task.objects.count() == 0
            or Category.objects.count() == 0
        ):
            call_command('seed_data', verbosity=0)
    except Exception as exc:
        print(f'[TaskFlow] Startup DB bootstrap warning: {exc}', file=sys.stderr)

    try:
        static_root = Path(settings.STATIC_ROOT)
        if not static_root.exists() or not any(static_root.iterdir()):
            call_command('collectstatic', interactive=False, verbosity=0)
    except Exception as exc:
        print(f'[TaskFlow] Startup collectstatic warning: {exc}', file=sys.stderr)


_bootstrap_production_state()

application = get_wsgi_application()
app = application
