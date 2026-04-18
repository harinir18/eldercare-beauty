import mysql.connector
from mysql.connector import Error

# Default configuration for the MySQL database
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Hani@2004', # Default XAMPP/WAMP empty password, change if necessary
}

DB_NAME = 'eldercare_db'

def get_db_connection(use_database=True):
    """
    Establish and return a connection to the MySQL server.
    If use_database is True, connects directly to eldercare_db.
    """
    config = DB_CONFIG.copy()
    if use_database:
        config['database'] = DB_NAME
        
    try:
        connection = mysql.connector.connect(**config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_db():
    """
    Initializes the database and creates necessary tables if they do not exist.
    """
    connection = get_db_connection(use_database=False)
    if not connection:
        print("Failed to connect to MySQL server. Check your credentials.")
        return

    cursor = connection.cursor()

    try:
        # Create Database Create
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        print(f"Database '{DB_NAME}' ensured.")

        # Switch to the database
        cursor.execute(f"USE {DB_NAME}")

        # 1. Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role ENUM('customer', 'beautician') NOT NULL
            )
        """)

        # 2. Create services table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INT AUTO_INCREMENT PRIMARY KEY,
                service_name VARCHAR(255) NOT NULL,
                price DECIMAL(10, 2) NOT NULL
            )
        """)

        # 3. Create bookings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                beautician_id INT NOT NULL,
                service_id INT NOT NULL,
                date DATETIME NOT NULL,
                status ENUM('pending', 'confirmed', 'completed', 'cancelled') DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (beautician_id) REFERENCES users(id),
                FOREIGN KEY (service_id) REFERENCES services(id)
            )
        """)

        # Seed initial services if empty
        cursor.execute("SELECT COUNT(*) FROM services")
        if cursor.fetchone()[0] == 0:
            services = [
                ('Haircut & Styling', 30.00),
                ('Manicure & Pedicure', 45.00),
                ('Facial Treatment', 50.00),
                ('Gentle Massage', 60.00),
                ('Basic Grooming', 25.00)
            ]
            cursor.executemany("INSERT INTO services (service_name, price) VALUES (%s, %s)", services)
            connection.commit()
            print("Services seeded.")

        print("Database initialized successfully.")
    except Error as e:
        print(f"Error initializing DB schema: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == '__main__':
    # Run this file directly to just init the DB
    init_db()
