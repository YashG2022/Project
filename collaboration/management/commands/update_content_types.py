from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType
from django.db import connection

class Command(BaseCommand):
    help = 'Updates database references from JobEasy to MasterManager'

    def handle(self, *args, **kwargs):
        # Update ContentType records
        count = ContentType.objects.filter(app_label='JobEasy').update(app_label='MasterManager')
        self.stdout.write(self.style.SUCCESS(f'Updated {count} ContentType records'))
        
        # Update django_migrations table
        with connection.cursor() as cursor:
            cursor.execute("UPDATE django_migrations SET app = 'MasterManager' WHERE app = 'JobEasy'")
            self.stdout.write(self.style.SUCCESS('Updated django_migrations table'))

        self.stdout.write(self.style.SUCCESS('Database references updated successfully'))
