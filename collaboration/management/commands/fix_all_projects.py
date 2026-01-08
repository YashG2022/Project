from django.core.management.base import BaseCommand
from collaboration.models import Project
import re

class Command(BaseCommand):
    help = 'Fixes all project titles that might be displaying incorrectly'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Show what would be changed without making changes')

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        projects = Project.objects.all()
        
        if not projects:
            self.stdout.write(self.style.WARNING('No projects found in the database'))
            return
            
        fixed_count = 0
        for project in projects:
            old_title = project.title
            should_fix = False
            new_title = old_title
            
            # Check if the title looks like a template variable
            if re.match(r'^\s*{{\s*.*\s*}}\s*$', old_title):
                should_fix = True
                # Extract what might be the intended title
                match = re.search(r'{{\s*(.*?)\s*}}', old_title)
                if match:
                    var_name = match.group(1).strip()
                    if var_name == 'project.title':
                        new_title = f"Project {project.id}"
                    else:
                        new_title = f"Project {var_name.replace('.', ' ')}"
            
            # Check if the title is empty or just whitespace
            elif not old_title or old_title.isspace():
                should_fix = True
                new_title = f"Project {project.id}"
            
            if should_fix:
                if dry_run:
                    self.stdout.write(self.style.WARNING(f'Would fix project {project.id}: "{old_title}" → "{new_title}"'))
                else:
                    project.title = new_title
                    project.save()
                    self.stdout.write(self.style.SUCCESS(f'Fixed project {project.id}: "{old_title}" → "{new_title}"'))
                fixed_count += 1
            else:
                self.stdout.write(self.style.SUCCESS(f'Project {project.id} title looks fine: "{old_title}"'))
        
        if fixed_count > 0:
            if dry_run:
                self.stdout.write(self.style.WARNING(f'Would fix {fixed_count} project(s). Run without --dry-run to apply changes.'))
            else:
                self.stdout.write(self.style.SUCCESS(f'Fixed {fixed_count} project(s).'))
        else:
            self.stdout.write(self.style.SUCCESS('All project titles look good!'))
