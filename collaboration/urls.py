from django.urls import path
from . import views

app_name = 'collaboration'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('create/', views.project_create, name='project_create'),
    path('<int:pk>/', views.project_detail, name='project_detail'),
    path('<int:pk>/delete/', views.project_delete, name='project_delete'),
    path('<int:project_pk>/task/add/', views.task_create, name='task_create'),
    path('task/<int:task_pk>/note/add/', views.note_add, name='note_add'),
    path('task/<int:pk>/status/<str:status>/', views.task_update_status, name='task_update_status'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task/<int:pk>/delete/', views.task_delete, name='task_delete'),
    path('note/<int:pk>/delete/', views.note_delete, name='note_delete'),
    path('search/', views.search, name='search'),
    path('activity/', views.activity_feed, name='activity_feed'),
]
