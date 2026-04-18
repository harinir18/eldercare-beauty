from flask import Blueprint, request, jsonify
from db import get_db_connection
import mysql.connector

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'customer') # Can be 'customer' or 'beautician'

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400
    if role not in ['customer', 'beautician']:
        return jsonify({"error": "Invalid role"}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor()
        # In a real app, hash the password! For simplicity here, we store it plain.
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
            (name, email, password, role)
        )
        connection.commit()
        return jsonify({"message": "Registration successful"}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email, role, password FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user or user['password'] != password:
            return jsonify({"error": "Invalid email or password"}), 401

        # Remove password from response
        del user['password']

        return jsonify({"message": "Login successful", "user": user}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@auth_bp.route('/beauticians', methods=['GET'])
def get_beauticians():
    """Returns a list of all beauticians."""
    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM users WHERE role = 'beautician'")
        beauticians = cursor.fetchall()
        return jsonify(beauticians), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()
