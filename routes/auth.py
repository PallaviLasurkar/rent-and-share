from flask import Blueprint, request, jsonify, session, current_app
from app import db, bcrypt
from models import User

auth_bp = Blueprint('auth', __name__)

# Register
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({'message': 'All fields are required'}), 400

    # check duplicate email
    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({'message': 'Email already registered'}), 400

    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    user = User(name=name, email=email, password=hashed)
    try:
        db.session.add(user)
        db.session.commit()
    except Exception as e:
        current_app.logger.error('DB error on register: %s', e)
        db.session.rollback()
        return jsonify({'message': 'Database error'}), 500

    return jsonify({'message': 'User registered successfully'}), 201

# Login
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'message': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'message': 'Invalid credentials'}), 400

    if not bcrypt.check_password_hash(user.password, password):
        return jsonify({'message': 'Invalid credentials'}), 400

    # store minimal session info
    session['user_id'] = user.id
    session['user_name'] = user.name

    return jsonify({'message': 'Login successful', 'name': user.name}), 200

# Logout
@auth_bp.route('/logout', methods=['POST'])
def logout():
    try:
        session.clear()
        resp = jsonify({'message': 'Logged out successfully'})
        # delete cookie explicitly (optional)
        resp.delete_cookie(current_app.config['SESSION_COOKIE_NAME'])

        return resp, 200
    except Exception:
        return jsonify({'message': 'Logout failed'}), 500
