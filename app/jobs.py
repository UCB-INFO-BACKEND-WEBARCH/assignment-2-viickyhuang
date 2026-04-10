
import time
from rq.decorators import job
from redis import Redis
import os
import time

redis_conn = Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))

@job('notifications', connection=redis_conn) #background task 
def send_due_date_notification(task_title):
    # Simulate sending a notification (e.g., print to console or log)

    """
    
The background job should:
1. Wait 5 seconds (simulating sending a notification)
2. Log a message: `Reminder: Task 'TASK_TITLE' is due soon!`
"""
    # print(f"Reminder: Task '{task_title}' (ID: {task_id}) is due within the next 24 hours!")
    time.sleep(5)
    print(f"Reminder: Task '{task_title}' is due soon!")