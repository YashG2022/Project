from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# #genai comment: Removed job and chatbot related views, keeping only task management functionality

def success_page(request):
    return render(request, 'success_page.html')

# About Us and Contact Us views have been removed as they are no longer needed