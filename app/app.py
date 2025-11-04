from flask import Flask, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

# Read environment variables (defined in docker-compose.yml)
DB_HOST = os.environ.get("DB_HOST", "db")
DB_USER = os.environ.get("DB_USER", "flaskuser")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "flaskpass")
DB_NAME = os.environ.get("DB_NAME", "flaskdb")

# Function to connect to the MySQL database
def get_db_connection():
    connection = None
    # Retry logic because MySQL may take a few seconds to start
    for i in range(10):
        try:
            connection = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
            if connection.is_connected():
                print("✅ Connected to MySQL database")
                return connection
        except mysql.connector.Error as err:
            print(f"⚠️ Attempt {i+1}: Unable to connect to MySQL ({err})")
            time.sleep(3)
    raise Exception("❌ Could not connect to MySQL after several attempts")

@app.route('/')
def index():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Create a table if it doesn’t exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS visitors (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50),
                message VARCHAR(255)
            )
        """)

        # Insert a sample record
        cursor.execute("INSERT INTO visitors (name, message) VALUES (%s, %s)", ("DockerUser", "Connected successfully!"))
        conn.commit()

        # Fetch all records
        cursor.execute("SELECT * FROM visitors")
        rows = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({
            "status": "success",
            "message": "Flask App connected to MySQL successfully!",
            "records": rows
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        })

if __name__ == '__main__':
    # Flask runs on port 5000 (exposed in Dockerfile and docker-compose.yml)
    app.run(host='0.0.0.0', port=5000, debug=True)
