#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import subprocess


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'farmacia.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # dacă rulăm direct `runserver`, executăm automat și migrațiile înainte
    if len(sys.argv) > 1 and sys.argv[1] == "runserver":
        print("📦 Creare migrații...")
        subprocess.call([sys.executable, "manage.py", "makemigrations"])
        print("🔄 Aplicare migrații...")
        subprocess.call([sys.executable, "manage.py", "migrate"])

    # apoi pornește serverul normal
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
