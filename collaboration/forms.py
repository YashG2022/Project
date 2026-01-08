from django import forms
from .models import Project, Task, Note

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'members']
        widgets = {
            'members': forms.CheckboxSelectMultiple
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'status', 'priority', 'due_date']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'priority': forms.Select(attrs={'class': 'priority-select'}),
        }

    def __init__(self, *args, **kwargs):
        project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)
        if project:
            from django.contrib.auth.models import User
            from django.db.models import Q
            self.fields['assigned_to'].queryset = User.objects.filter(
                Q(pk=project.owner.pk) | Q(joined_projects=project)
            ).distinct()

class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']
