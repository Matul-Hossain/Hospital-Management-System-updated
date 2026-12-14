
from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_connection

password = getpass("Enter your new admin password: ")
confirm = getpass("Confirm your new password: ")

if len(password) < 8:
    print("Password must be at least 8 characters.")
elif password != confirm:
    print("Passwords do not match.")
else:
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            UPDATE users
            SET password_hash = %s
            WHERE username = %s AND role = %s
            """,
            (password_hash, 'Mamun', 'admin')
        )

        connection.commit()

        if cursor.rowcount == 1:
            print("Admin password updated successfully!")
        else:
            print("Admin account not found or not updated.")

    except Exception as e:
        print("Error:", e)

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
