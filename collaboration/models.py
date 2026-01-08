from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse

class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_projects')
    members = models.ManyToManyField(User, related_name='joined_projects', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Task(models.Model):
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('DONE', 'Done'),
    ]
    
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TODO')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

class Note(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Activity(models.Model):
    """
    Model to track user activities across the platform.
    Uses a generic foreign key to link to any model (Project, Task, Note).
    """
    ACTION_CHOICES = [
        ('CREATE', 'Created'),
        ('UPDATE', 'Updated'),
        ('DELETE', 'Deleted'),
        ('STATUS', 'Changed Status'),
        ('ASSIGN', 'Assigned'),
        ('COMMENT', 'Commented'),
        ('JOIN', 'Joined'),
        ('LEAVE', 'Left'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Generic foreign key to link to any model
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Additional fields for context
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='activities', null=True, blank=True)
    target_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='targeted_activities')
    extra_data = models.JSONField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = 'Activities'
        ordering = ['-timestamp']
        
    def __str__(self):
        return f"{self.user.username} {self.get_action_display().lower()} {self.content_type}"
    
    def get_absolute_url(self):
        """Get URL to the related object based on content type"""
        if self.content_type.model == 'project':
            return reverse('collaboration:project_detail', args=[self.object_id])
        elif self.content_type.model == 'task':
            return reverse('collaboration:task_detail', args=[self.object_id])
        return '#'
    
    @property
    def action_verb(self):
        """Returns the past tense verb for the action"""
        return self.get_action_display().lower()
    
    @property
    def target_name(self):
        """Returns the name of the target object"""
        if self.content_object:
            return str(self.content_object)
        return "Unknown"
    
    @property
    def target_type(self):
        """Returns the type of the target object in a readable format"""
        if self.content_type:
            return self.content_type.model.title()
        return "Item"
