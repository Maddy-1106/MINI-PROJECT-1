import pymysql
import os

# Read the SQL file
sql_file_path = "backend/sql/schema.sql"

with open(sql_file_path, 'r') as f:
    sql_content = f.read()

# Connect to MySQL
try:
    connection = pymysql.connect(
        host='localhost',
        port=2006,
        user='root',
        password='1234567890',
        database='mysql'
    )
    cursor = connection.cursor()
    
    # Split SQL into separate statements and execute
    statements = sql_content.strip().split(';')
    for statement in statements:
        statement = statement.strip()
        if statement:
            print(f"Executing: {statement[:50]}...")
            try:
                cursor.execute(statement)
                connection.commit()
                print("✓ Executed successfully")
            except Exception as e:
                print(f"✗ Error: {e}")
    
    cursor.close()
    connection.close()
    print("\n✓ Database schema created successfully!")
    
except Exception as e:
    print(f"Connection error: {e}")
    print("Make sure MySQL is running on localhost:2006")
