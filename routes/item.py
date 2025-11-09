from flask import Blueprint, request, jsonify, current_app
from app import db
from models import Item
from sqlalchemy import text

item_bp = Blueprint('item', __name__)

# Add new item
@item_bp.route('/add', methods=['POST'])
def add_item():
    data = request.get_json() or {}
    name = data.get('name')
    description = data.get('description')
    price = data.get('price')
    image_url = data.get('image_url')
    user_id = data.get('user_id')

    if not name or not description or price is None:
        return jsonify({'error': 'All required fields must be filled.'}), 400

    try:
        item = Item(user_id=user_id or None, name=name, description=description, price=price, image_url=image_url or None)
        db.session.add(item)
        db.session.commit()
    except Exception as e:
        current_app.logger.error('Error inserting item: %s', e)
        db.session.rollback()
        return jsonify({'error': 'Failed to add item.'}), 500

    return jsonify({'message': 'Item added successfully!'}), 200


# Get all items
@item_bp.route('/list', methods=['GET'])
def list_items():
    user_id = request.args.get('user_id', type=int)
    try:
        if user_id:
            items = Item.query.filter_by(user_id=user_id).all()
        else:
            items = Item.query.all()

        results = []
        for it in items:
            results.append({
                'id': it.id,
                'user_id': it.user_id,
                'name': it.name,
                'description': it.description,
                'price': str(it.price),
                'image_url': it.image_url,
                'created_at': it.created_at.isoformat() if it.created_at else None
            })
    except Exception as e:
        current_app.logger.error('Error fetching items: %s', e)
        return jsonify({'error': 'Failed to load items.'}), 500

    return jsonify(results), 200


# Borrow request route (mounted under blueprint -> final path: /api/items/borrow)
@item_bp.route('/borrow', methods=['POST'])
def borrow_request():
    data = request.get_json() or {}
    item_id = data.get('item_id')
    start_date = data.get('start_date')
    end_date = data.get('end_date')

    if not item_id or not start_date or not end_date:
        return jsonify({'error': 'Missing required fields.'}), 400

    try:
        # Ensure borrow table exists (simple schema)
        create_sql = text("""
            CREATE TABLE IF NOT EXISTS borrow (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        db.session.execute(create_sql)
        db.session.commit()

        insert_sql = text("""
            INSERT INTO borrow (item_id, start_date, end_date) 
            VALUES (:item_id, :start_date, :end_date)
        """)
        db.session.execute(insert_sql, {'item_id': item_id, 'start_date': start_date, 'end_date': end_date})
        db.session.commit()
    except Exception as e:
        current_app.logger.error('Error inserting borrow request: %s', e)
        db.session.rollback()
        return jsonify({'error': 'Failed to process borrow request.'}), 500

    return jsonify({'message': 'Borrow request submitted successfully!'}), 200
