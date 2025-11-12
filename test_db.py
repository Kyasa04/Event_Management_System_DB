import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="admin@123",  # change this to your correct MySQL password
    database="event_management"
)
if conn.is_connected():
    print("✅ Connection successful!")

cursor = conn.cursor()
cursor.execute("SHOW TABLES;")
for table in cursor:
    print(table)

conn.close()
