"""

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-generated |
| `name` | String(50) | Required, unique, max 50 characters |
| `color` | String(7) | Optional, hex color code (e.g., `#FF5733`) |

### Task

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-generated |
| `title` | String(100) | Required, max 100 characters |
| `description` | Text | Optional, max 500 characters |
| `completed` | Boolean | Default: `false` |
| `due_date` | DateTime | Optional, ISO 8601 format |
| `category_id` | Integer | Foreign key to Category (optional) |
| `created_at` | DateTime | Auto-generated |
| `updated_at` | DateTime | Auto-updated on changes |
"""

from flask import Blueprint, request, jsonify, Flask
from flask_sqlalchemy import SQLAlchemy
from app import db

# app = Flask(__name__)

# # app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todos.db'
# # app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# # db = SQLAlchemy(app)

class TaskModel(db.Model):
    __tablename__ = "tasks"
    id          = db.Column(db.Integer, primary_key=True) 
    title       = db.Column(db.String(100), nullable=False) 
    description = db.Column(db.Text, nullable=True) 
    completed   = db.Column(db.Boolean, default=False)
    due_date    = db.Column(db.DateTime, nullable=True) 
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at  = db.Column(db.DateTime, default=db.func.current_timestamp()) 
    updated_at  = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "category_id": self.category_id,
            #"category": self.category.to_dict() if self.category else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }

class CategoryModel(db.Model):
    __tablename__ = "categories"
    id    = db.Column(db.Integer, primary_key=True)
    name  = db.Column(db.String(50), nullable=False, unique=True)
    color = db.Column(db.String(7), nullable=True)

    tasks = db.relationship('TaskModel', backref='category', lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            #"tasks": [t.to_dict() for t in self.tasks]
        }
    
"""
## Data Models

### Task

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-generated |
| `title` | String(100) | Required, max 100 characters |
| `description` | Text | Optional, max 500 characters |
| `completed` | Boolean | Default: `false` |
| `due_date` | DateTime | Optional, ISO 8601 format |
| `category_id` | Integer | Foreign key to Category (optional) |
| `created_at` | DateTime | Auto-generated |
| `updated_at` | DateTime | Auto-updated on changes |

### Category

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-generated |
| `name` | String(50) | Required, unique, max 50 characters |
| `color` | String(7) | Optional, hex color code (e.g., `#FF5733`) |

**Relationship:** A Category has many Tasks. A Task belongs to one Category (optional).

---"""