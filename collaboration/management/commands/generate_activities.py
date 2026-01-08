from django.core.management.base import BaseCommand
from collaboration.models import Activity, Project, Task, Note
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
import random
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Generates realistic activities for testing the activity feed'

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=20, help='Number of activities to generate')

    def handle(self, *args, **options):
        count = options['count']
        
        # Get users, projects, tasks
        users = list(User.objects.all())
        if not users:
            self.stdout.write(self.style.ERROR('No users found in the database'))
            return
            
        projects = list(Project.objects.all())
        if not projects:
            self.stdout.write(self.style.ERROR('No projects found in the database'))
            return
            
        tasks = list(Task.objects.all())
        notes = list(Note.objects.all())
        
        # Content types
        project_ct = ContentType.objects.get_for_model(Project)
        task_ct = ContentType.objects.get_for_model(Task)
        note_ct = ContentType.objects.get_for_model(Note)
        
        # Action types with weights (more common actions have higher weights)
        actions = [
            ('CREATE', 5),
            ('UPDATE', 5),
            ('DELETE', 1),
            ('STATUS', 4),
            ('ASSIGN', 3),
            ('COMMENT', 4),
            ('JOIN', 1),
            ('LEAVE', 1),
        ]
        
        # Generate random activities
        activities_created = 0
        for i in range(count):
            # Pick a random user
            user = random.choice(users)
            
            # Pick a random action based on weights
            action = random.choices([a[0] for a in actions], weights=[a[1] for a in actions], k=1)[0]
            
            # Pick a random project
            project = random.choice(projects)
            
            # Generate a random timestamp within the last 30 days
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            timestamp = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
            
            # Extra data and target user
            extra_data = None
            target_user = None
            
            # Determine content type and object based on action
            if action in ['CREATE', 'UPDATE', 'DELETE']:
                # Pick what kind of object was created/updated/deleted
                content_type_choice = random.choices([project_ct, task_ct, note_ct], weights=[1, 3, 2], k=1)[0]
                
                if content_type_choice == project_ct:
                    content_object = project
                    object_id = project.id
                elif content_type_choice == task_ct and tasks:
                    content_object = random.choice(tasks)
                    object_id = content_object.id
                    project = content_object.project
                elif content_type_choice == note_ct and notes:
                    content_object = random.choice(notes)
                    object_id = content_object.id
                    project = content_object.task.project
                else:
                    # Fallback to project if no tasks/notes
                    content_object = project
                    object_id = project.id
                    content_type_choice = project_ct
                
                if action == 'DELETE':
                    extra_data = {'title': f"{content_type_choice.model.title()} {object_id}"}
            
            elif action == 'STATUS':
                # Status change is for tasks
                if tasks:
                    content_object = random.choice(tasks)
                    object_id = content_object.id
                    project = content_object.project
                    content_type_choice = task_ct
                    status_choices = ['To Do', 'In Progress', 'Done']
                    extra_data = {'status': random.choice(status_choices)}
                else:
                    # Skip if no tasks
                    continue
            
            elif action == 'ASSIGN':
                # Assignment is for tasks
                if tasks:
                    content_object = random.choice(tasks)
                    object_id = content_object.id
                    project = content_object.project
                    content_type_choice = task_ct
                    target_user = random.choice(users)
                else:
                    # Skip if no tasks
                    continue
            
            elif action == 'COMMENT':
                # Comment is for notes
                if notes:
                    content_object = random.choice(notes)
                    object_id = content_object.id
                    project = content_object.task.project
                    content_type_choice = note_ct
                else:
                    # Skip if no notes
                    continue
            
            elif action in ['JOIN', 'LEAVE']:
                # Join/Leave is for projects
                content_object = project
                object_id = project.id
                content_type_choice = project_ct
            
            # Create the activity with the generated data
            activity = Activity.objects.create(
                user=user,
                action=action,
                content_type=content_type_choice,
                object_id=object_id,
                project=project,
                target_user=target_user,
                extra_data=extra_data,
                timestamp=timestamp
            )
            
            activities_created += 1
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created {activities_created} test activities'))
