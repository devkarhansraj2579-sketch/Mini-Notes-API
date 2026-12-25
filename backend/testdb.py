from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("DESCRIBE users")

print("\n--- USERS TABLE STRUCTURE ---")

for column in cursor.fetchall():
    print(column)

cursor.close()
connection.close()