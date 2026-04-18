from flask import Blueprint, request, jsonify
from db import get_db_connection

booking_bp = Blueprint('booking_bp', __name__)

@booking_bp.route('/services', methods=['GET'])
def get_services():
    """Returns a list of all available beauty services."""
    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, service_name, price FROM services")
        services = cursor.fetchall()
        # Ensure price is converted to float for JSON serialization
        for s in services:
            s['price'] = float(s['price'])
        return jsonify(services), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@booking_bp.route('/bookings', methods=['POST'])
def create_booking():
    """Creates a new booking."""
    data = request.json
    user_id = data.get('user_id')
    beautician_id = data.get('beautician_id')
    service_id = data.get('service_id')
    date = data.get('date') # Expected format: 'YYYY-MM-DD HH:MM:SS'

    if not all([user_id, beautician_id, service_id, date]):
        return jsonify({"error": "All fields (user_id, beautician_id, service_id, date) are required"}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO bookings (user_id, beautician_id, service_id, date) VALUES (%s, %s, %s, %s)",
            (user_id, beautician_id, service_id, date)
        )
        connection.commit()
        return jsonify({"message": "Booking created successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@booking_bp.route('/bookings/<int:user_id>/<role>', methods=['GET'])
def get_bookings(user_id, role):
    """Gets all bookings for a specific user (either as customer or beautician)."""
    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        if role == 'customer':
            query = """
                SELECT b.id, b.date, b.status, s.service_name, s.price, u.name as beautician_name
                FROM bookings b
                JOIN services s ON b.service_id = s.id
                JOIN users u ON b.beautician_id = u.id
                WHERE b.user_id = %s
                ORDER BY b.date DESC
            """
        elif role == 'beautician':
            query = """
                SELECT b.id, b.date, b.status, s.service_name, s.price, u.name as customer_name
                FROM bookings b
                JOIN services s ON b.service_id = s.id
                JOIN users u ON b.user_id = u.id
                WHERE b.beautician_id = %s
                ORDER BY b.date DESC
            """
        else:
            return jsonify({"error": "Invalid role"}), 400

        cursor.execute(query, (user_id,))
        bookings = cursor.fetchall()
        for b in bookings:
            b['price'] = float(b['price'])
            # Format datetime object to string
            if hasattr(b['date'], 'strftime'):
                b['date'] = b['date'].strftime('%Y-%m-%d %H:%M:%S')

        return jsonify(bookings), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@booking_bp.route('/bookings/<int:booking_id>', methods=['PUT'])
def update_booking_status(booking_id):
    """Updates the status of a booking (e.g., 'confirmed', 'completed', 'cancelled')."""
    data = request.json
    status = data.get('status')

    if status not in ['pending', 'confirmed', 'completed', 'cancelled']:
        return jsonify({"error": "Invalid status"}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor()
        cursor.execute("UPDATE bookings SET status = %s WHERE id = %s", (status, booking_id))
        connection.commit()
        return jsonify({"message": f"Booking {booking_id} status updated to {status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()

@booking_bp.route('/bookings/<int:booking_id>', methods=['DELETE'])
def delete_booking(booking_id):
    """Cancels/deletes a booking."""
    connection = get_db_connection()
    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = connection.cursor()
        # For simplicity, we just set it to cancelled or completely delete it.
        # Requirements said "Cancel booking", let's update status to cancelled instead of hard delete.
        # But we also have a PUT for update. Let's just hard delete for the DELETE method or update to cancelled.
        cursor.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", (booking_id,))
        connection.commit()
        return jsonify({"message": f"Booking {booking_id} cancelled"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        connection.close()
