import hashlib
import sqlite3

# Generate hash for block
def generate_hash(data):
    return hashlib.sha256(data.encode()).hexdigest()


# Get last block hash
def get_last_hash():

    conn = sqlite3.connect("digital_mb.db")
    cursor = conn.cursor()

    cursor.execute("SELECT hash FROM measurements ORDER BY id DESC LIMIT 1")

    result = cursor.fetchone()

    conn.close()

    if result is None:
        return "0"
    else:
        return result[0]


# Verify blockchain integrity
def verify_chain():

    conn = sqlite3.connect("digital_mb.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM measurements ORDER BY id")
    rows = cursor.fetchall()

    conn.close()

    for i in range(1, len(rows)):

        previous_block = rows[i-1]
        current_block = rows[i]

        # previous_hash should match previous block hash
        if current_block[7] != previous_block[8]:
            return False

    return True