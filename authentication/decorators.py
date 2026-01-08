from django.shortcuts import redirect, render
from django.http import HttpResponseForbidden
from functools import wraps

def admin_required(view_func):
    """
    Decorator that checks if the user is an admin.
    If the user is not an admin, they will be redirected to a 403 page.
    """
    # #genai comment: Decorator to check if user has admin role
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        # Fallback to superuser status if UserProfile doesn't exist
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
            
        try:
            if hasattr(request.user, 'profile') and request.user.profile.is_admin():
                return view_func(request, *args, **kwargs)
        except Exception as e:
            # If there's an error with UserProfile, allow superusers
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
        
        return render(request, '403.html', status=403)
    
    return _wrapped_view

def is_admin_or_owner(view_func):
    """
    Decorator that checks if the user is an admin or the owner of the project.
    If the user is not an admin or the owner, they will be redirected to a 403 page.
    """
    # #genai comment: Decorator to check if user is admin or project owner
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        # Fallback to superuser status if UserProfile doesn't exist
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
            
        # Get the project from kwargs
        pk = kwargs.get('pk') or kwargs.get('project_pk')
        if not pk:
            return view_func(request, *args, **kwargs)
        
        # Import here to avoid circular imports
        from collaboration.models import Project
        try:
            project = Project.objects.get(pk=pk)
            if request.user == project.owner:
                return view_func(request, *args, **kwargs)
                
            # Check if user is admin
            if hasattr(request.user, 'profile') and request.user.profile.is_admin():
                return view_func(request, *args, **kwargs)
                
        except Exception as e:
            # If there's an error with UserProfile, allow superusers
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
        
        return render(request, '403.html', status=403)
    
    return _wrapped_view
