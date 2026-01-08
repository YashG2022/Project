from django.core.management.base import BaseCommand
from collaboration.models import Project

class Command(BaseCommand):
    help = 'Fixes project titles that might be displaying incorrectly'

    def handle(self, *args, **options):
        projects = Project.objects.all()
        
        if not projects:
            self.stdout.write(self.style.WARNING('No projects found in the database'))
            return
            
        for project in projects:
            old_title = project.title
            
            # Check if the title looks like a template variable
            if old_title.startswith('{{') and old_title.endswith('}}'):
                # Extract what might be the intended title
                intended_title = old_title.strip('{}').strip()
                
                # If it's "project.title", replace with a default title
                if intended_title == 'project.title':
                    new_title = f"Project {project.id}"
                    project.title = new_title
                    project.save()
                    self.stdout.write(self.style.SUCCESS(f'Fixed project {project.id}: "{old_title}" → "{new_title}"'))
            else:
                self.stdout.write(self.style.SUCCESS(f'Project {project.id} title looks fine: "{old_title}"'))
        
        self.stdout.write(self.style.SUCCESS('Finished checking all projects'))
