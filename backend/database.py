
import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="4083mamun@@",
        database="hospital_db"
    )

    return connection
