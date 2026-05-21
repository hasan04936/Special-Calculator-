import sqlite3
import os
import csv
from datetime import datetime

# --- PROFESSIONAL DEPLOYMENT FIX ---
# This creates a folder in the user's hidden AppData directory (Safe for databases)
APP_DATA_DIR = os.path.join(os.getenv('APPDATA'), "PremiumCalculator")
os.makedirs(APP_DATA_DIR, exist_ok=True) # Creates the folder if it doesn't exist

DB_PATH = os.path.join(APP_DATA_DIR, "premium_calculator.db")
# -----------------------------------


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expression TEXT,
            result TEXT,
            calc_date TEXT,
            calc_time TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    cursor.execute('INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)', ("tax_rate", "15.0"))
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note TEXT,
            remind_date TEXT,
            remind_time TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')
    conn.commit()
    conn.close()


def get_setting(key, default_value=""):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else default_value


def set_setting(key, value):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', (key, str(value)))
    conn.commit()
    conn.close()


def save_calculation(expression, result):
    if not expression or expression.strip() == "" or result == "0":
        return
    now = datetime.now()
    calc_date = now.strftime("%Y-%m-%d")
    calc_time = now.strftime("%I:%M %p")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO history (expression, result, calc_date, calc_time) VALUES (?, ?, ?, ?)',
                   (expression, result, calc_date, calc_time))
    conn.commit()
    conn.close()


def get_daily_history(date_str):
    """Fetches calculations for a specific date only."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT expression, result, calc_time FROM history WHERE calc_date = ? ORDER BY id DESC',
                   (date_str,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_dates():
    """Fetches a list of all dates that have calculations."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT calc_date FROM history ORDER BY calc_date DESC')
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]


def export_history_to_csv(filepath):
    """Exports the entire ledger to an Excel-compatible CSV."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT calc_date, calc_time, expression, result FROM history ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()

    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Date', 'Time', 'Calculation', 'Result'])
        writer.writerows(rows)


def add_reminder(note, date_str, time_str):
    """Saves a new reminder in the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO reminders (note, remind_date, remind_time) VALUES (?, ?, ?)',
                   (note, date_str, time_str))
    conn.commit()
    conn.close()


def get_pending_reminders():
    """Fetches all pending reminders."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, note, remind_date, remind_time FROM reminders WHERE status = \'pending\'')
    rows = cursor.fetchall()
    conn.close()
    return rows


def mark_reminder_fired(reminder_id):
    """Marks a reminder as fired in the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE reminders SET status = \'fired\' WHERE id = ?', (reminder_id,))
    conn.commit()
    conn.close()


def delete_reminder(reminder_id):
    """Deletes a reminder from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
    conn.commit()
    conn.close()


def get_all_reminders():
    """Fetches all reminders ordered by date and time."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, note, remind_date, remind_time, status FROM reminders ORDER BY remind_date DESC, remind_time DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows