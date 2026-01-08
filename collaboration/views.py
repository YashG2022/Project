from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Project, Task, Note, Activity
from .forms import ProjectForm, TaskForm, NoteForm
from django.db.models import Q, Prefetch
from authentication.decorators import admin_required, is_admin_or_owner
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.contenttypes.models import ContentType

@login_required(login_url='login')
def dashboard(request):
    projects = Project.objects.filter(Q(owner=request.user) | Q(members=request.user)).distinct()
    
    # Get recent activities for the user's projects
    recent_activities = Activity.objects.filter(
        Q(project__in=projects) | Q(user=request.user)
    ).select_related('user', 'project', 'target_user', 'content_type').order_by('-timestamp')[:10]
    
    return render(request, 'collaboration/dashboard.html', {
        'projects': projects,
        'recent_activities': recent_activities
    })

@admin_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            
            # Owner is already set, so the signal will use it
            project.save()
            
            # Save many-to-many relationships
            form.save_m2m()
            return redirect('collaboration:dashboard')
    else:
        form = ProjectForm()
    return render(request, 'collaboration/project_form.html', {'form': form, 'title': 'Create New Project'})

@login_required(login_url='login')
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    # Access control: only members or owner
    if request.user != project.owner and request.user not in project.members.all():
        return render(request, '403.html', status=403) # Or redirect

    tasks = project.tasks.all()
    
    # Get project-specific activities
    project_activities = Activity.objects.filter(project=project).select_related(
        'user', 'target_user', 'content_type'
    ).order_by('-timestamp')[:5]
    
    return render(request, 'collaboration/project_detail.html', {
        'project': project, 
        'tasks': tasks,
        'project_activities': project_activities
    })

@login_required(login_url='login')
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, project=project)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            
            # Set the user for activity tracking
            task._user_cache = request.user
            
            task.save()
            return redirect('collaboration:project_detail', pk=project.pk)
    else:
        form = TaskForm(project=project)
    return render(request, 'collaboration/task_form.html', {'form': form, 'project': project, 'title': 'Add Task'})

@login_required(login_url='login')
def note_add(request, task_pk):
    task = get_object_or_404(Task, pk=task_pk)
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.task = task
            note.author = request.user
            note.save()
            return redirect('collaboration:project_detail', pk=task.project.pk)
    else:
        form = NoteForm()
    return render(request, 'collaboration/note_form.html', {'form': form, 'task': task, 'title': 'Add Note'})

@login_required(login_url='login')
def task_update_status(request, pk, status):
    task = get_object_or_404(Task, pk=pk)
    # Access control
    if request.user != task.project.owner and request.user not in task.project.members.all():
         return render(request, '403.html', status=403)
    
    if status in ['TODO', 'IN_PROGRESS', 'DONE']:
        # Store the old status for activity tracking
        old_status = task.status
        task.status = status
        
        # Set the user for activity tracking
        task._user_cache = request.user
        
        # Save with update_fields to trigger the right signal handler
        task.save(update_fields=['status'])
    
    return redirect('collaboration:project_detail', pk=task.project.pk)

@login_required(login_url='login')
def task_detail(request, pk):
    # #genai comment: Added task detail view to display all notes and task information
    task = get_object_or_404(Task, pk=pk)
    
    # Access control: only project members or owner
    if request.user != task.project.owner and request.user not in task.project.members.all():
        return render(request, '403.html', status=403)
    
    notes = task.notes.all().order_by('-created_at')
    
    return render(request, 'collaboration/task_detail.html', {
        'task': task,
        'notes': notes,
        'project': task.project
    })

@admin_required
def project_delete(request, pk):
    # #genai comment: Added project delete functionality
    project = get_object_or_404(Project, pk=pk)
    
    if request.method == 'POST':
        # Store project info before deletion for activity tracking
        project_title = project.title
        content_type = ContentType.objects.get_for_model(Project)
        
        # Delete the project
        project.delete()
        
        # Create activity record manually since the signal won't have access to the user
        Activity.objects.create(
            user=request.user,
            action='DELETE',
            content_type=content_type,
            object_id=pk,
            extra_data={'title': project_title}
        )
        
        return redirect('collaboration:dashboard')
    
    return render(request, 'collaboration/confirm_delete.html', {
        'object': project,
        'object_type': 'Project',
        'cancel_url': 'collaboration:project_detail',
        'pk': pk
    })

@login_required(login_url='login')
def task_delete(request, pk):
    # #genai comment: Added task delete functionality
    task = get_object_or_404(Task, pk=pk)
    project_pk = task.project.pk
    
    # Only project owner or members can delete tasks
    if request.user != task.project.owner and request.user not in task.project.members.all():
        return HttpResponseForbidden("You don't have permission to delete this task")
    
    if request.method == 'POST':
        # Store task info before deletion for activity tracking
        task_title = task.title
        project = task.project
        content_type = ContentType.objects.get_for_model(Task)
        
        # Delete the task
        task.delete()
        
        # Create activity record manually since the signal won't have access to the user
        Activity.objects.create(
            user=request.user,
            action='DELETE',
            content_type=content_type,
            object_id=pk,
            project=project,
            extra_data={'title': task_title}
        )
        
        return redirect('collaboration:project_detail', pk=project_pk)
    
    return render(request, 'collaboration/confirm_delete.html', {
        'object': task,
        'object_type': 'Task',
        'cancel_url': 'collaboration:task_detail',
        'pk': pk
    })

@login_required(login_url='login')
def note_delete(request, pk):
    # #genai comment: Added note delete functionality
    note = get_object_or_404(Note, pk=pk)
    task_pk = note.task.pk
    
    # Only note author, project owner or task assignee can delete notes
    if request.user != note.author and request.user != note.task.project.owner and request.user != note.task.assigned_to:
        return HttpResponseForbidden("You don't have permission to delete this note")
    
    if request.method == 'POST':
        # Store note info before deletion for activity tracking
        note_title = note.title
        project = note.task.project
        content_type = ContentType.objects.get_for_model(Note)
        
        # Delete the note
        note.delete()
        
        # Create activity record manually since the signal won't have access to the user
        Activity.objects.create(
            user=request.user,
            action='DELETE',
            content_type=content_type,
            object_id=pk,
            project=project,
            extra_data={'title': note_title}
        )
        
        return redirect('collaboration:task_detail', pk=task_pk)
    
    return render(request, 'collaboration/confirm_delete.html', {
        'object': note,
        'object_type': 'Note',
        'cancel_url': 'collaboration:task_detail',
        'pk': task_pk
    })

@login_required(login_url='login')
def search(request):
    # #genai comment: Comprehensive search functionality
    query = request.GET.get('q', '')
    search_type = request.GET.get('type', 'all')
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    assigned_filter = request.GET.get('assigned_to', '')
    due_date_filter = request.GET.get('due_date', '')
    
    projects = []
    tasks = []
    notes = []
    
    # Get all projects the user has access to (moved outside the query check)
    user_projects = Project.objects.filter(
        Q(owner=request.user) | Q(members=request.user)
    ).distinct()
    
    if query:
        
        # Filter projects
        if search_type in ['all', 'projects']:
            projects = user_projects.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        
        # Filter tasks
        if search_type in ['all', 'tasks']:
            tasks_query = Task.objects.filter(project__in=user_projects)
            
            # Apply task-specific filters
            if status_filter:
                tasks_query = tasks_query.filter(status=status_filter)
            
            if priority_filter:
                tasks_query = tasks_query.filter(priority=priority_filter)
                
            if assigned_filter:
                if assigned_filter == 'me':
                    tasks_query = tasks_query.filter(assigned_to=request.user)
                elif assigned_filter == 'unassigned':
                    tasks_query = tasks_query.filter(assigned_to__isnull=True)
                else:
                    try:
                        user_id = int(assigned_filter)
                        tasks_query = tasks_query.filter(assigned_to_id=user_id)
                    except (ValueError, TypeError):
                        pass
            
            if due_date_filter:
                from datetime import datetime, timedelta
                today = datetime.now().date()
                
                if due_date_filter == 'today':
                    tasks_query = tasks_query.filter(due_date=today)
                elif due_date_filter == 'tomorrow':
                    tasks_query = tasks_query.filter(due_date=today + timedelta(days=1))
                elif due_date_filter == 'week':
                    tasks_query = tasks_query.filter(due_date__range=[today, today + timedelta(days=7)])
                elif due_date_filter == 'overdue':
                    tasks_query = tasks_query.filter(due_date__lt=today)
            
            # Apply text search
            tasks = tasks_query.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        
        # Filter notes
        if search_type in ['all', 'notes']:
            notes = Note.objects.filter(
                Q(task__project__in=user_projects) & 
                (Q(title__icontains=query) | Q(content__icontains=query))
            )
    
    # Get all users for the assigned_to filter
    project_users = User.objects.filter(
        Q(owned_projects__in=user_projects) | Q(joined_projects__in=user_projects)
    ).distinct()
    
    context = {
        'query': query,
        'projects': projects,
        'tasks': tasks,
        'notes': notes,
        'search_type': search_type,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'assigned_filter': assigned_filter,
        'due_date_filter': due_date_filter,
        'project_users': project_users,
        'task_status_choices': Task.STATUS_CHOICES,
        'task_priority_choices': Task.PRIORITY_CHOICES,
        'user_projects': user_projects  # Add user_projects to context for empty state suggestions
    }
    
    return render(request, 'collaboration/search_results.html', context)


@login_required(login_url='login')
def activity_feed(request):
    """
    Display an activity feed of recent actions across all projects the user has access to.
    """
    # Get all projects the user has access to
    user_projects = Project.objects.filter(
        Q(owner=request.user) | Q(members=request.user)
    ).distinct()
    
    # Filter activities to only show those related to the user's projects
    activities = Activity.objects.filter(
        Q(project__in=user_projects) | 
        Q(user=request.user)  # Also include user's own activities
    ).select_related('user', 'project', 'target_user', 'content_type')
    
    # Filter by project if specified
    project_filter = request.GET.get('project')
    if project_filter:
        try:
            project = Project.objects.get(pk=project_filter)
            if request.user == project.owner or request.user in project.members.all():
                activities = activities.filter(project=project)
        except (Project.DoesNotExist, ValueError):
            pass
    
    # Filter by activity type if specified
    activity_type = request.GET.get('type')
    if activity_type:
        activities = activities.filter(action=activity_type)
    
    # Filter by user if specified
    user_filter = request.GET.get('user')
    if user_filter:
        try:
            user_id = int(user_filter)
            activities = activities.filter(user_id=user_id)
        except (ValueError, TypeError):
            pass
    
    # Pagination
    paginator = Paginator(activities, 20)  # Show 20 activities per page
    page = request.GET.get('page')
    
    try:
        activities_page = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page
        activities_page = paginator.page(1)
    except EmptyPage:
        # If page is out of range, deliver last page of results
        activities_page = paginator.page(paginator.num_pages)
    
    # Get all projects for the filter dropdown
    user_projects_for_filter = user_projects.order_by('title')
    
    # Get all users from the user's projects for the filter dropdown
    project_users = User.objects.filter(
        Q(owned_projects__in=user_projects) | Q(joined_projects__in=user_projects)
    ).distinct().order_by('username')
    
    context = {
        'activities': activities_page,
        'projects': user_projects_for_filter,
        'project_users': project_users,
        'selected_project': project_filter,
        'selected_type': activity_type,
        'selected_user': user_filter,
        'activity_types': Activity.ACTION_CHOICES
    }
    
    return render(request, 'collaboration/activity_feed.html', context)
