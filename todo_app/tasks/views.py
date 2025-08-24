from django.shortcuts import render

# Create your views here.
import logging
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from tasks.models import Task
from tasks.utils import initialize_database

logger = logging.getLogger(__name__)

# Initialize database on startup
initialize_database()


def task_list(request):
    """Render the task list page"""
    try:
        status_filter = request.GET.get('status', '')
        if status_filter:
            tasks = Task.get_by_status(status_filter)
        else:
            tasks = Task.get_all()

        return render(request, 'tasks/task_list.html', {
            'tasks': tasks,
            'current_status': status_filter
        })
    except Exception as e:
        logger.error(f"Error rendering task list: {e}")
        return render(request, 'tasks/error.html', {
            'error_message': 'Failed to load tasks'
        })


def task_detail(request, task_id):
    """Render the task detail page"""
    try:
        task = Task.get_by_id(task_id)
        if not task:
            return render(request, 'tasks/404.html', status=404)

        return render(request, 'tasks/task_detail.html', {'task': task})
    except Exception as e:
        logger.error(f"Error rendering task detail {task_id}: {e}")
        return render(request, 'tasks/error.html', {
            'error_message': 'Failed to load task details'
        })


def task_create(request):
    """Render the task creation form"""
    return render(request, 'tasks/task_form.html', {'form_action': 'create'})


def task_edit(request, task_id):
    """Render the task edit form"""
    try:
        task = Task.get_by_id(task_id)
        if not task:
            return render(request, 'tasks/404.html', status=404)

        return render(request, 'tasks/task_form.html', {
            'task': task,
            'form_action': 'edit'
        })
    except Exception as e:
        logger.error(f"Error rendering edit form for task {task_id}: {e}")
        return render(request, 'tasks/error.html', {
            'error_message': 'Failed to load edit form'
        })


@csrf_exempt
def handle_task_form(request):
    """Handle task creation/update from form submission"""
    if request.method == 'POST':
        try:
            task_id = request.POST.get('task_id')
            title = request.POST.get('title')
            description = request.POST.get('description', '')
            due_date = request.POST.get('due_date')
            status = request.POST.get('status', 'pending')

            # Validate required fields
            if not title:
                return render(request, 'tasks/task_form.html', {
                    'error': 'Title is required',
                    'task': Task.get_by_id(task_id) if task_id else None,
                    'form_action': 'edit' if task_id else 'create'
                })

            if task_id:
                # Update existing task
                task = Task.get_by_id(task_id)
                if not task:
                    return render(request, 'tasks/404.html', status=404)

                task.title = title
                task.description = description
                task.due_date = due_date
                task.status = status
            else:
                # Create new task
                task = Task(
                    title=title,
                    description=description,
                    due_date=due_date,
                    status=status
                )

            if task.save():
                return redirect('task_list')
            else:
                return render(request, 'tasks/task_form.html', {
                    'error': 'Failed to save task',
                    'task': task if task_id else None,
                    'form_action': 'edit' if task_id else 'create'
                })

        except Exception as e:
            logger.error(f"Error handling task form: {e}")
            return render(request, 'tasks/task_form.html', {
                'error': 'Internal server error',
                'task': Task.get_by_id(task_id) if task_id else None,
                'form_action': 'edit' if task_id else 'create'
            })

    return redirect('task_list')