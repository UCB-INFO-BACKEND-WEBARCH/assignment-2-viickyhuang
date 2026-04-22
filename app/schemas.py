from marshmallow import Schema, fields, validate, ValidationError
from app.models import CategoryModel

def validate_category_id(category_id):
    if category_id is not None:
        category = CategoryModel.query.get(category_id)
        if not category:
            raise ValidationError("Category not found")
    return category_id


class TaskSchema(Schema): #any subset of fields can be updated 
    """
    ```

    **Response (validation error):** `400 Bad Request`
    ```json
    {
        "errors": {
            "title": ["Length must be between 1 and 100."],
            "description": ["Length must not exceed 500."]
        }
    }
    ```"""
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1,max=100), error="Length must be between 1 and 100.")
    description = fields.Str(required=False, validate=validate.Length(max=500), error="Length must not exceed 500.")
    completed = fields.Boolean(required=False, default=False)
    due_date = fields.DateTime(required=False) 
    category_id = fields.Int(required=False, validate=validate_category_id)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
class TaskCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1,max=100), error="Length must be between 1 and 100.")
    description = fields.Str(required=False, validate=validate.Length(max=500), error="Length must not exceed 500.")
    #completed = fields.Boolean(required=False, default=False)
    due_date = fields.DateTime(required=False)
    category_id = fields.Int(required=False, validate=validate_category_id)

class TaskUpdateSchema(Schema):
    title = fields.Str(required=False, validate=validate.Length(min=1,max=100), error="Length must be between 1 and 100.")
    description = fields.Str(required=False, validate=validate.Length(max=500), error="Length must not exceed 500.")
    completed = fields.Boolean(required=False)
    due_date = fields.DateTime(required=False)
    category_id = fields.Int(required=False, validate=validate_category_id)
    #don't update created_at or updated_at or id

class CategorySchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(max=50))
    color = fields.Str(validate=validate.Regexp(r'^#[0-9a-fA-F]{6}$'))  
    tasks = fields.Nested(TaskSchema, many=True)
    """
    **Validation Rules:**
- `title`: Required, 1-100 characters
- `description`: Optional, max 500 characters
- `due_date`: Optional, must be valid ISO 8601 format
- `category_id`: Optional, must reference an existing category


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


**Validation Rules:**
- `name`: Required, 1-50 characters, must be unique
- `color`: Optional, must be valid hex format (`#RRGGBB`)
    """
