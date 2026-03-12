import sqlite3

def create_table():

    conn = sqlite3.connect("digital_mb.db")
    cursor = conn.cursor()

    # Measurement table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS measurements(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        engineer TEXT,
        work TEXT,
        quantity REAL,
        gps TEXT,
        photo TEXT,
        timestamp TEXT,
        previous_hash TEXT,
        hash TEXT
    )
    """)

    # User table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()