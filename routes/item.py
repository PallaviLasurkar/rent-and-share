from flask import Blueprint, request, jsonify, current_app
from app import db
from models import Item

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
        # price might be string - SQLAlchemy Numeric will accept Decimal/str too
        item = Item(user_id=user_id or None, name=name, description=description, price=price, image_url=image_url or None)
        db.session.add(item)
        db.session.commit()
    except Exception as e:
        current_app.logger.error('Error inserting item: %s', e)
        db.session.rollback()
        return jsonify({'error': 'Failed to add item.'}), 500

    return jsonify({'message': 'Item added successfully!'}), 200

# Get all items (optionally filter by user_id)
@item_bp.route('/list', methods=['GET'])
def list_items():
    user_id = request.args.get('user_id', type=int)
    try:
        if user_id:
            items = Item.query.filter_by(user_id=user_id).all()
        else:
            items = Item.query.all()

        # convert items to dicts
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
