from django.urls import path
from . import views

urlpatterns = [
    path('tasks/', views.TaskListAPI.as_view(), name='api_task_list'),
    path('tasks/<int:task_id>/', views.TaskDetailAPI.as_view(), name='api_task_detail'),
    path('tasks/status/<str:status>/', views.task_by_status_api, name='api_task_by_status'),
]