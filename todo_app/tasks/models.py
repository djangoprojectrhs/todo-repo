from django.db import models

# Create your models here.

from datetime import datetime
from .utils import execute_query
import logging

logger = logging.getLogger(__name__)


class Task:
    """Task model without using Django ORM"""

    def __init__(self, id=None, title="", description="", due_date=None, status="pending",
                 created_at=None, updated_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.due_date = due_date
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at

    @classmethod
    def from_dict(cls, data):
        """Create a Task instance from a dictionary"""
        return cls(
            id=data.get('id'),
            title=data.get('title', ''),
            description=data.get('description', ''),
            due_date=data.get('due_date'),
            status=data.get('status', 'pending'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def to_dict(self):
        """Convert Task instance to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def to_json(self):
        """Convert Task instance to JSON-serializable dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date.strftime('%Y-%m-%d %H:%M:%S') if self.due_date else None,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }

    def save(self):
        """Save task to database"""
        try:
            if self.id:
                # Update existing task
                query = """
                    UPDATE tasks 
                    SET title = %s, description = %s, due_date = %s, status = %s 
                    WHERE id = %s
                """
                execute_query(query, (self.title, self.description, self.due_date, self.status, self.id))
                logger.info(f"Task updated successfully: {self.id}")
            else:
                # Insert new task
                query = """
                    INSERT INTO tasks (title, description, due_date, status) 
                    VALUES (%s, %s, %s, %s)
                """
                self.id = execute_query(query, (self.title, self.description, self.due_date, self.status))
                logger.info(f"Task created successfully: {self.id}")

            return True
        except Exception as e:
            logger.error(f"Error saving task: {e}")
            return False

    def delete(self):
        """Delete task from database"""
        if not self.id:
            return False

        try:
            query = "DELETE FROM tasks WHERE id = %s"
            result = execute_query(query, (self.id,))
            logger.info(f"Task deleted successfully: {self.id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting task: {e}")
            return False

    @classmethod
    def get_all(cls):
        """Get all tasks from database"""
        try:
            query = "SELECT * FROM tasks ORDER BY created_at DESC"
            rows = execute_query(query, fetch=True)

            tasks = []
            for row in rows:
                task = cls.from_dict(row)
                tasks.append(task)

            logger.info(f"Retrieved {len(tasks)} tasks from database")
            return tasks
        except Exception as e:
            logger.error(f"Error fetching tasks: {e}")
            return []

    @classmethod
    def get_by_id(cls, task_id):
        """Get a task by ID"""
        try:
            query = "SELECT * FROM tasks WHERE id = %s"
            rows = execute_query(query, (task_id,), fetch=True)

            if rows:
                return cls.from_dict(rows[0])
            return None
        except Exception as e:
            logger.error(f"Error fetching task {task_id}: {e}")
            return None

    @classmethod
    def get_by_status(cls, status):
        """Get tasks by status"""
        try:
            query = "SELECT * FROM tasks WHERE status = %s ORDER BY created_at DESC"
            rows = execute_query(query, (status,), fetch=True)

            tasks = []
            for row in rows:
                task = cls.from_dict(row)
                tasks.append(task)

            logger.info(f"Retrieved {len(tasks)} tasks with status '{status}'")
            return tasks
        except Exception as e:
            logger.error(f"Error fetching tasks with status '{status}': {e}")
            return []
