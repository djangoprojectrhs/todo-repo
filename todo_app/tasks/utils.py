import MySQLdb
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def get_db_connection():
    """Create and return a MySQL database connection"""
    try:
        conn = MySQLdb.connect(
            host=settings.DATABASES['default']['HOST'],
            user=settings.DATABASES['default']['USER'],
            passwd=settings.DATABASES['default']['PASSWORD'],
            db=settings.DATABASES['default']['NAME'],
            charset='utf8mb4',
            autocommit=True
        )
        logger.info("Database connection established successfully")
        return conn
    except MySQLdb.Error as e:
        logger.error(f"Database connection failed: {e}")
        raise


def initialize_database():
    """Initialize the database with required tables"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Create tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                due_date DATETIME,
                status ENUM('pending', 'in_progress', 'completed') DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)

        logger.info("Database initialized successfully")
        cursor.close()
        conn.close()
    except MySQLdb.Error as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def execute_query(query, params=None, fetch=False):
    """Execute a SQL query and return results if needed"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(query, params)

        if fetch:
            result = cursor.fetchall()
        else:
            result = cursor.lastrowid

        conn.commit()
        cursor.close()
        conn.close()

        return result
    except MySQLdb.Error as e:
        logger.error(f"Query execution failed: {e} - Query: {query} - Params: {params}")
        raise