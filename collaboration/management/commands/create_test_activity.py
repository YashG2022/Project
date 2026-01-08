from django.core.management.base import BaseCommand
from collaboration.models import Activity, Project
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = 'Creates a test activity to verify activity feed functionality'

    def handle(self, *args, **options):
        # Get the first user
        user = User.objects.first()
        if not user:
            self.stdout.write(self.style.ERROR('No users found in the database'))
            return
            
        # Get the first project
        project = Project.objects.first()
        if not project:
            self.stdout.write(self.style.ERROR('No projects found in the database'))
            return
            
        # Get content type for Project
        content_type = ContentType.objects.get_for_model(Project)
        
        # Create a test activity
        activity = Activity.objects.create(
            user=user,
            action='CREATE',
            content_type=content_type,
            object_id=project.id,
            project=project,
            extra_data={'test': True, 'message': 'This is a test activity'}
        )
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created test activity with ID: {activity.id}'))
