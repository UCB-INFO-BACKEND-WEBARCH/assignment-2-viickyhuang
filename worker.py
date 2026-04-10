from app import create_app
from rq import Worker
from redis import Redis
import os

redis_conn = Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))

app = create_app()



if __name__ == '__main__':
    with app.app_context():
        worker = Worker(['notifications'], connection=redis_conn)
        worker.work()