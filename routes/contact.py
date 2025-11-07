from flask import Blueprint, request, jsonify, current_app
from app import db
from models import ContactMessage

contact_bp = Blueprint('contact', __name__)

@contact_bp.route('/', methods=['POST'])
def send_contact():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    subject = data.get('subject')
    message = data.get('message')

    if not name or not email or not subject or not message:
        return jsonify({'error': 'All fields are required'}), 400

    cm = ContactMessage(name=name, email=email, subject=subject, message=message)
    try:
        db.session.add(cm)
        db.session.commit()
    except Exception as e:
        current_app.logger.error('Error inserting contact message: %s', e)
        db.session.rollback()
        return jsonify({'error': 'Failed to send message'}), 500

    return jsonify({'message': 'Message sent successfully!'}), 200
