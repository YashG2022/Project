from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from authentication.models import UserProfile

class Command(BaseCommand):
    help = 'Set a user as admin or member'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username of the user')
        parser.add_argument(
            '--role',
            type=str,
            default='ADMIN',
            choices=['ADMIN', 'MEMBER'],
            help='Role to set for the user (default: ADMIN)'
        )

    def handle(self, *args, **options):
        username = options['username']
        role = options['role']
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f'User "{username}" does not exist')
        
        try:
            profile = UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=user)
        
        profile.role = role
        profile.save()
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully set user "{username}" as {role}')
        )
