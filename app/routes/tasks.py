from flask import Blueprint, request, jsonify
from ..schemas import TaskSchema, TaskCreateSchema, TaskUpdateSchema
from ..models import TaskModel, CategoryModel
from flask.views import MethodView
from flask_smorest import Api, Blueprint, abort
from app import db
from datetime import datetime, timedelta
from rq import Queue
from redis import Redis
from app.jobs import send_due_date_notification
from marshmallow import ValidationError

#Blueprint("items", __name__, description="Operations on items")
tasks_blp = Blueprint("tasks", __name__, description="Operations on tasks")


@tasks_blp.route("/tasks")
class TaskList(MethodView):
    #@tasks_blp.response(200, TaskSchema(many=True))
    def get(self):
        """Returns a list of all tasks.

        **Query Parameters:**
        - `completed` (optional): Filter by completion status (`true` or `false`)
        """
        query = TaskModel.query

        # Optional filters
        
        completed = request.args.get('completed')
        if completed:
            query = query.filter_by(completed=(completed.lower() == 'true'))

        tasks = query.all()
        task_dicts = [task.to_dict() for task in tasks]
        for t in task_dicts:
            if t["category_id"]:
                category = CategoryModel.query.get(t["category_id"])
                t["category"] = category.to_dict() if category else None

        return jsonify({"tasks": task_dicts}), 200
    
    #@tasks_blp.arguments(TaskCreateSchema)
    @tasks_blp.response(201, TaskSchema)
    def post(self):
        """Creates a new task."""
        schema = TaskCreateSchema()

        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return jsonify({"errors": err.messages}), 400
        new_task = TaskModel(**data)
        db.session.add(new_task)
        db.session.commit()

        notification_queued = False
        if new_task.due_date:
            now = datetime.now()
            if now < new_task.due_date < now + timedelta(hours=24):
                
                
                job = send_due_date_notification.delay(new_task.title)

                notification_queued = True
        return jsonify({"task": new_task.to_dict(), "notification_queued": notification_queued}), 201

@tasks_blp.route("/tasks/<int:task_id>")
class Task(MethodView):

    @tasks_blp.response(200, TaskSchema)
    def get(self, task_id):
        task = TaskModel.query.get(task_id)

        if not task:
            #abort(404, message="Task not found")
            return jsonify({"error": "Task not found"}), 404

        if task.category_id:
            category = CategoryModel.query.get(task.category_id)
            task_dict = task.to_dict()
            task_dict["category"] = category.to_dict() if category else None
            return jsonify(task_dict), 200
        
        return jsonify(task.to_dict()), 200
        #return task, 200
    
    @tasks_blp.arguments(TaskUpdateSchema)
    @tasks_blp.response(200, TaskSchema)
    def put(self, task_data, task_id):
        """
                #### PUT /tasks/:id

        Updates an existing task with validation.

        **Request Body:** (any subset of fields)
        ```json
        {
            "completed": true
        }
        ```

        **Response (success):** `200 OK` with updated task

        ---
        """
        task = TaskModel.query.get_or_404(task_id)
        
        for key, value in task_data.items():
            setattr(task, key, value)
        
        db.session.commit()
        return jsonify(task.to_dict()), 200
    
    def delete(self, task_id):
        task = TaskModel.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return jsonify({"message": f"Task deleted"}), 200

