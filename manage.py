#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import subprocess
import time

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'farmacia.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable?"
        ) from exc

    # dacă rulăm direct `runserver`, executăm automat și migrațiile înainte
    if len(sys.argv) > 1 and sys.argv[1] == "runserver":
        print("📦 Creare migrații...")
        subprocess.call([sys.executable, "manage.py", "makemigrations"])
        print("🔄 Aplicare migrații...")
        subprocess.call([sys.executable, "manage.py", "migrate"])

        print("\n🚀 Server pornit pe portul 8014")
        print("🌐 Accesează aplicațiile pe următoarele linkuri:\n")
        print("🔗 ManagerGeneral:  http://127.0.0.1:8014/manager/dashboard/")
        print("🔗 Farmacist:       http://127.0.0.1:8014/farmacist/login/")
        print("🔗 Doctor:          http://127.0.0.1:8014/doctor/login/")
        print("🔗 Client:          http://127.0.0.1:8014/client/login/\n")

        # setează portul implicit 8014 dacă nu a fost dat altul
        if len(sys.argv) == 2:
            sys.argv.append("8014")

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
