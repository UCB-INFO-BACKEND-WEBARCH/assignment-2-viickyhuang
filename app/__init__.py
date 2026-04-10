#from queue import Queue

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from redis import Redis
from rq import Queue 
from marshmallow import ValidationError

import os


db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://postgres:password@db:5432/postgres')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    redis_conn = Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))

    db.init_app(app)
    migrate.init_app(app, db)

    with app.app_context():
        db.create_all()

    from .routes.tasks import tasks_blp
    from .routes.categories import category_blp
    app.register_blueprint(tasks_blp)
    app.register_blueprint(category_blp)

    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        return jsonify({"errors": e.messages}), 400

    return app