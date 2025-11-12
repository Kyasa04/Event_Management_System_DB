import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # your MySQL username
        password="your_password_here",  # replace with your actual MySQL password
        database="event_management"
    )
