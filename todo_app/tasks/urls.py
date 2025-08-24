from django.urls import path
from . import views

urlpatterns = [
    # Template URLs
    path('', views.task_list, name='task_list'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>/edit/', views.task_edit, name='task_edit'),
    path('tasks/handle-form/', views.handle_task_form, name='handle_task_form'),
]