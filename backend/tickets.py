import sqlite3
from datetime import datetime

DB_NAME = "support.db"

def create_ticket(user_query):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query TEXT,
        status TEXT,
        created_at TEXT
    )
    ''')

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "INSERT INTO tickets (query, status, created_at) VALUES (?, ?, ?)",
        (user_query, "OPEN", current_time)
    )

    conn.commit()
    conn.close()


def get_tickets():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets")

    tickets = cursor.fetchall()

    conn.close()

    return tickets
def close_ticket(ticket_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tickets SET status='CLOSED' WHERE id=?",
        (ticket_id,)
    )

    conn.commit()
    conn.close()
def total_tickets():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets")

    count = cursor.fetchone()[0]

    conn.close()

    return count


def open_tickets():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status='OPEN'")

    count = cursor.fetchone()[0]

    conn.close()

    return count


def closed_tickets():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status='CLOSED'")

    count = cursor.fetchone()[0]

    conn.close()

    return count