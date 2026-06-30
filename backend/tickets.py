import sqlite3
from datetime import datetime

DB_NAME = "support.db"

def initialize_database():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       query TEXT,
       status TEXT,
       assigned_to TEXT,
       chat_id TEXT,
       created_at TEXT
    )
    ''')

    conn.commit()

    conn.close()


def create_ticket(user_query, chat_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        query TEXT,

        status TEXT,

        assigned_to TEXT,

        chat_id TEXT,

        created_at TEXT
    )
    ''')

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        """
        INSERT INTO tickets
        (query, status, assigned_to, chat_id, created_at)

        VALUES (?, ?, ?, ?, ?)
        """,

        (
            user_query,
            "OPEN",
            "HUMAN AGENT",
            str(chat_id),
            current_time
        )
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

    cursor.execute(
        "SELECT COUNT(*) FROM tickets WHERE status='OPEN'"
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count


def closed_tickets():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM tickets WHERE status='CLOSED'"
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count


def get_chat_id(ticket_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT chat_id FROM tickets WHERE id=?",
        (ticket_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return None
def has_open_ticket(chat_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM tickets

        WHERE chat_id=? AND status='OPEN'
        """,
        (str(chat_id),)
    )

    result = cursor.fetchone()

    conn.close()

    return result

initialize_database()