from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Project, Task, Note, Activity
from django.contrib.auth.models import User


def create_activity(user, action, content_object, project=None, target_user=None, extra_data=None):
    """Helper function to create activity records"""
    if not user or not content_object:
        return None
    
    # Get content type
    content_type = ContentType.objects.get_for_model(content_object)
    
    # If project is not provided but content_object has a project attribute, use that
    if not project and hasattr(content_object, 'project'):
        project = content_object.project
    
    # Create the activity
    activity = Activity.objects.create(
        user=user,
        action=action,
        content_type=content_type,
        object_id=content_object.id,
        project=project,
        target_user=target_user,
        extra_data=extra_data
    )
    return activity


@receiver(post_save, sender=Project)
def project_activity(sender, instance, created, **kwargs):
    """Track project creation and updates"""
    if created:
        # Don't need to track the creator as they're already the owner
        create_activity(
            user=instance.owner,
            action='CREATE',
            content_object=instance
        )


@receiver(post_delete, sender=Project)
def project_deleted(sender, instance, **kwargs):
    """Track project deletion"""
    # We can't use create_activity here since the instance is being deleted
    # and won't have an ID after the transaction completes
    # Instead, we'll create a special activity record without a content_object
    user = kwargs.get('user', None)  # This requires passing user explicitly in the delete method
    if not user and hasattr(instance, 'owner'):
        user = instance.owner
    
    if user:
        content_type = ContentType.objects.get_for_model(sender)
        Activity.objects.create(
            user=user,
            action='DELETE',
            content_type=content_type,
            object_id=instance.id,
            extra_data={'title': instance.title}
        )


@receiver(m2m_changed, sender=Project.members.through)
def project_membership_changed(sender, instance, action, pk_set, **kwargs):
    """Track when users join or leave a project"""
    if action == 'post_add':
        for user_id in pk_set:
            try:
                user = User.objects.get(id=user_id)
                create_activity(
                    user=user,
                    action='JOIN',
                    content_object=instance,
                    project=instance
                )
            except User.DoesNotExist:
                pass
    
    elif action == 'post_remove':
        for user_id in pk_set:
            try:
                user = User.objects.get(id=user_id)
                create_activity(
                    user=user,
                    action='LEAVE',
                    content_object=instance,
                    project=instance
                )
            except User.DoesNotExist:
                pass


@receiver(post_save, sender=Task)
def task_activity(sender, instance, created, update_fields=None, **kwargs):
    """Track task creation, updates, and status changes"""
    # Determine the user performing the action
    user = kwargs.get('user', None)
    if not user and hasattr(instance, '_user_cache'):
        # If we've cached the user on the instance
        user = instance._user_cache
    
    if created:
        create_activity(
            user=user,
            action='CREATE',
            content_object=instance,
            project=instance.project
        )
    else:
        # Check if status was updated
        if update_fields and 'status' in update_fields:
            create_activity(
                user=user,
                action='STATUS',
                content_object=instance,
                project=instance.project,
                extra_data={'status': instance.get_status_display()}
            )
        # Check if assignment changed
        elif update_fields and 'assigned_to' in update_fields and instance.assigned_to:
            create_activity(
                user=user,
                action='ASSIGN',
                content_object=instance,
                project=instance.project,
                target_user=instance.assigned_to
            )
        else:
            create_activity(
                user=user,
                action='UPDATE',
                content_object=instance,
                project=instance.project
            )


@receiver(post_save, sender=Note)
def note_activity(sender, instance, created, **kwargs):
    """Track note creation and updates"""
    if created:
        create_activity(
            user=instance.author,
            action='COMMENT',
            content_object=instance,
            project=instance.task.project
        )
    else:
        create_activity(
            user=instance.author,
            action='UPDATE',
            content_object=instance,
            project=instance.task.project
        )


@receiver(post_delete, sender=Note)
def note_deleted(sender, instance, **kwargs):
    """Track note deletion"""
    user = kwargs.get('user', None)
    if not user:
        user = instance.author
    
    if user and hasattr(instance, 'task') and hasattr(instance.task, 'project'):
        content_type = ContentType.objects.get_for_model(sender)
        Activity.objects.create(
            user=user,
            action='DELETE',
            content_type=content_type,
            object_id=instance.id,
            project=instance.task.project,
            extra_data={'title': instance.title}
        )
