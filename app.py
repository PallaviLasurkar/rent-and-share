from flask import Flask
from flask_cors import CORS
from extensions import db, bcrypt
import os

def create_app():
    app = Flask(__name__, static_folder='public', static_url_path='/')
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rentandshare.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change_this_secret_key')

    # Initialize extensions
    CORS(app, supports_credentials=True)
    db.init_app(app)
    bcrypt.init_app(app)

    # Import models so SQLAlchemy knows them
    from models import User, ContactMessage, Item

    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.contact import contact_bp
    from routes.item import item_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(contact_bp, url_prefix='/api/contact')
    app.register_blueprint(item_bp, url_prefix='/api/items')

    # Serve index.html for frontend
    @app.route('/')
    def index():
        return app.send_static_file('index.html')

    # Create tables
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=3000, debug=True)
