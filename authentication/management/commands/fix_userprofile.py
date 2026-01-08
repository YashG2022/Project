from django.core.management.base import BaseCommand
from django.db import connection
from django.contrib.auth.models import User
from authentication.models import UserProfile
import traceback

class Command(BaseCommand):
    help = 'Fix UserProfile table issues'

    def handle(self, *args, **options):
        # Check if the UserProfile table exists
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='authentication_userprofile';
            """)
            table_exists = cursor.fetchone() is not None
        
        if not table_exists:
            self.stdout.write(self.style.WARNING('UserProfile table does not exist. Creating it...'))
            
            # Create the table manually
            with connection.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE "authentication_userprofile" (
                        "id" integer NOT NULL PRIMARY KEY AUTOINCREMENT,
                        "role" varchar(10) NOT NULL,
                        "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED
                    );
                """)
                
                # Create index for user_id
                cursor.execute("""
                    CREATE UNIQUE INDEX "authentication_userprofile_user_id_key" 
                    ON "authentication_userprofile" ("user_id");
                """)
                
            self.stdout.write(self.style.SUCCESS('UserProfile table created successfully!'))
        else:
            self.stdout.write(self.style.SUCCESS('UserProfile table already exists.'))
        
        # Create UserProfile for users that don't have one
        users_without_profile = 0
        for user in User.objects.all():
            try:
                # Try to access the profile
                profile = user.profile
            except:
                # Create profile if it doesn't exist
                try:
                    UserProfile.objects.create(user=user, role='MEMBER')
                    users_without_profile += 1
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error creating profile for {user.username}: {str(e)}'))
                    traceback.print_exc()
        
        if users_without_profile > 0:
            self.stdout.write(self.style.SUCCESS(f'Created profiles for {users_without_profile} users.'))
        else:
            self.stdout.write(self.style.SUCCESS('All users have profiles.'))
        
        # Set the first user as admin if no admin exists
        try:
            admin_exists = UserProfile.objects.filter(role='ADMIN').exists()
            if not admin_exists and User.objects.exists():
                first_user = User.objects.first()
                profile = UserProfile.objects.get(user=first_user)
                profile.role = 'ADMIN'
                profile.save()
                self.stdout.write(self.style.SUCCESS(f'Set {first_user.username} as admin.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error setting admin: {str(e)}'))
            traceback.print_exc()
