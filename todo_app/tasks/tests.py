from django.test import TestCase

# Create your tests here.
import json
from django.test import TestCase, Client
from django.urls import reverse
from tasks.models import Task
from tasks.utils import execute_query


class TaskAPITestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # Clear any existing test data
        execute_query("DELETE FROM tasks")

    def test_create_task(self):
        """Test creating a new task via API"""
        response = self.client.post(
            reverse('api_task_list'),
            data=json.dumps({
                'title': 'Test Task',
                'description': 'Test Description',
                'status': 'pending'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn('id', response.json())
        self.assertEqual(response.json()['title'], 'Test Task')

    def test_get_tasks(self):
        """Test retrieving tasks via API"""
        # Create a test task first
        task = Task(title='Test Task', description='Test Description')
        task.save()

        response = self.client.get(reverse('api_task_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['tasks']), 1)
        self.assertEqual(response.json()['tasks'][0]['title'], 'Test Task')

    def test_get_task_detail(self):
        """Test retrieving a specific task via API"""
        task = Task(title='Test Task', description='Test Description')
        task.save()

        response = self.client.get(reverse('api_task_detail', args=[task.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], 'Test Task')

    def test_update_task(self):
        """Test updating a task via API"""
        task = Task(title='Test Task', description='Test Description')
        task.save()

        response = self.client.put(
            reverse('api_task_detail', args=[task.id]),
            data=json.dumps({
                'title': 'Updated Task',
                'status': 'completed'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], 'Updated Task')
        self.assertEqual(response.json()['status'], 'completed')

    def test_delete_task(self):
        """Test deleting a task via API"""
        task = Task(title='Test Task', description='Test Description')
        task.save()

        response = self.client.delete(reverse('api_task_detail', args=[task.id]))
        self.assertEqual(response.status_code, 200)

        # Verify the task was deleted
        response = self.client.get(reverse('api_task_detail', args=[task.id]))
        self.assertEqual(response.status_code, 404)

    def test_get_tasks_by_status(self):
        """Test retrieving tasks by status via API"""
        # Create test tasks with different statuses
        task1 = Task(title='Pending Task', status='pending')
        task1.save()

        task2 = Task(title='Completed Task', status='completed')
        task2.save()

        response = self.client.get(reverse('api_task_by_status', args=['pending']))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['tasks']), 1)
        self.assertEqual(response.json()['tasks'][0]['status'], 'pending')


class TaskViewModelTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        execute_query("DELETE FROM tasks")

    def test_task_list_view(self):
        """Test the task list view"""
        response = self.client.get(reverse('task_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/task_list.html')

    def test_task_create_view(self):
        """Test the task creation form view"""
        response = self.client.get(reverse('task_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/task_form.html')

    def test_task_form_submission(self):
        """Test submitting the task form"""
        response = self.client.post(reverse('handle_task_form'), {
            'title': 'Test Task',
            'description': 'Test Description',
            'status': 'pending'
        })

        self.assertEqual(response.status_code, 302)  # Should redirect
        self.assertEqual(response.url, reverse('task_list'))

        # Verify the task was created
        tasks = Task.get_all()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].title, 'Test Task')
