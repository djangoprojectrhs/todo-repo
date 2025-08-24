import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from tasks.models import Task
from tasks.utils import initialize_database

logger = logging.getLogger(__name__)

# Initialize database on startup
initialize_database()


@method_decorator(csrf_exempt, name='dispatch')
class TaskListAPI(View):
    """API endpoint for listing and creating tasks"""

    def get(self, request):
        """Get all tasks"""
        try:
            tasks = Task.get_all()
            tasks_data = [task.to_json() for task in tasks]
            return JsonResponse({'tasks': tasks_data}, status=200)
        except Exception as e:
            logger.error(f"Error fetching tasks: {e}")
            return JsonResponse({'error': 'Internal server error'}, status=500)

    def post(self, request):
        """Create a new task"""
        try:
            data = json.loads(request.body)

            # Validate required fields
            if not data.get('title'):
                return JsonResponse({'error': 'Title is required'}, status=400)

            task = Task(
                title=data.get('title'),
                description=data.get('description', ''),
                due_date=data.get('due_date'),
                status=data.get('status', 'pending')
            )

            if task.save():
                return JsonResponse(task.to_json(), status=201)
            else:
                return JsonResponse({'error': 'Failed to create task'}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return JsonResponse({'error': 'Internal server error'}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class TaskDetailAPI(View):
    """API endpoint for retrieving, updating, and deleting a specific task"""

    def get(self, request, task_id):
        """Get a specific task"""
        try:
            task = Task.get_by_id(task_id)
            if not task:
                return JsonResponse({'error': 'Task not found'}, status=404)

            return JsonResponse(task.to_json(), status=200)
        except Exception as e:
            logger.error(f"Error fetching task {task_id}: {e}")
            return JsonResponse({'error': 'Internal server error'}, status=500)

    def put(self, request, task_id):
        """Update a task"""
        try:
            task = Task.get_by_id(task_id)
            if not task:
                return JsonResponse({'error': 'Task not found'}, status=404)

            data = json.loads(request.body)

            # Update task properties
            if 'title' in data:
                task.title = data['title']
            if 'description' in data:
                task.description = data['description']
            if 'due_date' in data:
                task.due_date = data['due_date']
            if 'status' in data:
                task.status = data['status']

            if task.save():
                return JsonResponse(task.to_json(), status=200)
            else:
                return JsonResponse({'error': 'Failed to update task'}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            logger.error(f"Error updating task {task_id}: {e}")
            return JsonResponse({'error': 'Internal server error'}, status=500)

    def delete(self, request, task_id):
        """Delete a task"""
        try:
            task = Task.get_by_id(task_id)
            if not task:
                return JsonResponse({'error': 'Task not found'}, status=404)

            if task.delete():
                return JsonResponse({'message': 'Task deleted successfully'}, status=200)
            else:
                return JsonResponse({'error': 'Failed to delete task'}, status=500)
        except Exception as e:
            logger.error(f"Error deleting task {task_id}: {e}")
            return JsonResponse({'error': 'Internal server error'}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def task_by_status_api(request, status):
    """API endpoint for getting tasks by status"""
    try:
        valid_statuses = ['pending', 'in_progress', 'completed']
        if status not in valid_statuses:
            return JsonResponse({'error': 'Invalid status'}, status=400)

        tasks = Task.get_by_status(status)
        tasks_data = [task.to_json() for task in tasks]
        return JsonResponse({'tasks': tasks_data}, status=200)
    except Exception as e:
        logger.error(f"Error fetching tasks with status '{status}': {e}")
        return JsonResponse({'error': 'Internal server error'}, status=500)