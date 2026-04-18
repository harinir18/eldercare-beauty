from flask import Flask
from flask_cors import CORS
from db import init_db
import traceback

def create_app():
    # Initialize the flask application
    app = Flask(__name__)
    
    # Enable Cross-Origin Resource Sharing so our frontend (which might be served from a different origin locally) can access the API
    CORS(app)

    # Initialize the database schema if it doesn't already exist
    init_db()

    # Import and register routing blueprints
    from routes.auth_routes import auth_bp
    from routes.booking_routes import booking_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(booking_bp, url_prefix='/api')

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "An internal server error occurred.", "details": traceback.format_exc()}, 500

    return app

if __name__ == '__main__':
    app = create_app()
    # Run the server on port 5000 with debug mode enabled
    app.run(host='0.0.0.0', port=5000, debug=True)
