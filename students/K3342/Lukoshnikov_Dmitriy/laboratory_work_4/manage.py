import os
import sys
import django
from django.core.management import call_command, execute_from_command_line
from django.db import connections
from hotels.database import local_database

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotels.settings')
    with local_database():
        if sys.argv[1:2] == ['runserver'] and os.environ.get('RUN_MAIN') != 'true':
            django.setup()
            call_command('migrate', interactive=False, verbosity=0)
            call_command('demo')
            connections.close_all()
        execute_from_command_line(sys.argv)
