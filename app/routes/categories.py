from flask import Blueprint, request, jsonify
from ..schemas import CategorySchema
from ..models import CategoryModel
from flask.views import MethodView
from flask_smorest import Api, Blueprint, abort
#from app import db
from datetime import datetime, timedelta
from rq import Queue
from redis import Redis
from app.jobs import send_due_date_notification
"""

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-generated |
| `name` | String(50) | Required, unique, max 50 characters |
| `color` | String(7) | Optional, hex color code (e.g., `#FF5733`) |
"""

#from flask import Blueprint, request, jsonify
from app import db

category_blp = Blueprint("categories", __name__, description="Operations on categories")

@category_blp.route("/categories")
class CategoryList(MethodView):
    @category_blp.response(200, CategorySchema(many=True))
    def get(self):
        categories = CategoryModel.query.all()
        results = []
        for c in categories: 
            cat_dict = c.to_dict()
            cat_dict["task_count"] = len(c.tasks)
            results.append(cat_dict)
            
        return jsonify({ "categories": results }), 200
    

    @category_blp.arguments(CategorySchema)
    @category_blp.response(201, CategorySchema)
    def post(self, category_data):
        #Checking the unique name 
        existing_cat = CategoryModel.query.filter_by(name=category_data['name']).first()
        if existing_cat:
            #abort(400, message="Category with this name already exists.")
            return jsonify({"errors": {"name": ["Category with this name already exists."]}}), 400
        cat = CategoryModel(**category_data) 
        db.session.add(cat)
        db.session.commit()

        return jsonify(cat.to_dict()), 201
    
@category_blp.route("/categories/<int:cat_id>")
class Category(MethodView):
    @category_blp.response(200, CategorySchema)
    def get(self, cat_id):
        cat = CategoryModel.query.get(cat_id)
        if not cat:
            #abort(404, message="Category not found")
            return jsonify({"error": "Category not found"}), 404
        if cat.tasks:
            cat_dict = cat.to_dict()
            cat_dict["tasks"] = []
            for t in cat.tasks:
                t_dict = t.to_dict()
                appended_task = {
                    "id": t_dict["id"],
                    "title": t_dict["title"],
                    "completed": t_dict["completed"]
                }
                cat_dict["tasks"].append(appended_task)
            return jsonify(cat_dict), 200
        return jsonify(cat.to_dict()), 200
    
    def delete(self, cat_id):
        cat = CategoryModel.query.get_or_404(cat_id)
        if cat.tasks: 
            return jsonify({"error": "Cannot delete category with existing tasks. Move or delete tasks first."}), 400
        db.session.delete(cat)
        db.session.commit()
        return jsonify({"message": "Category deleted"}), 200