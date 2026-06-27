from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime, date

app = Flask(__name__, static_folder='static')
CORS(app)

DB_PATH = os.environ.get('DB_PATH', 'tracker.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tracker (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day_number INTEGER UNIQUE NOT NULL,
            date TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            completed_at TEXT,
            note TEXT DEFAULT ''
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    # Set start date if not already set
    existing = conn.execute("SELECT value FROM config WHERE key='start_date'").fetchone()
    if not existing:
        today = date.today().isoformat()
        conn.execute("INSERT INTO config (key, value) VALUES ('start_date', ?)", (today,))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    conn = get_db()
    row = conn.execute("SELECT value FROM config WHERE key='start_date'").fetchone()
    conn.close()
    start_date = row['value'] if row else date.today().isoformat()
    return jsonify({'start_date': start_date})

@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json
    conn = get_db()
    if 'start_date' in data:
        conn.execute("INSERT OR REPLACE INTO config (key, value) VALUES ('start_date', ?)", (data['start_date'],))
        # Clear all existing days when resetting
        conn.execute("DELETE FROM tracker")
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

@app.route('/api/days', methods=['GET'])
def get_days():
    conn = get_db()
    rows = conn.execute("SELECT * FROM tracker ORDER BY day_number").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/days/<int:day_number>', methods=['POST'])
def update_day(day_number):
    data = request.json
    conn = get_db()
    completed = 1 if data.get('completed') else 0
    completed_at = datetime.now().isoformat() if completed else None
    note = data.get('note', '')
    today = date.today().isoformat()

    conn.execute('''
        INSERT INTO tracker (day_number, date, completed, completed_at, note)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(day_number) DO UPDATE SET
            completed=excluded.completed,
            completed_at=excluded.completed_at,
            note=excluded.note
    ''', (day_number, today, completed, completed_at, note))
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    conn = get_db()
    total_done = conn.execute("SELECT COUNT(*) as c FROM tracker WHERE completed=1").fetchone()['c']
    row = conn.execute("SELECT value FROM config WHERE key='start_date'").fetchone()
    conn.close()
    start_date = row['value'] if row else date.today().isoformat()
    start = date.fromisoformat(start_date)
    today = date.today()
    days_elapsed = (today - start).days + 1
    current_day = min(days_elapsed, 90)
    return jsonify({
        'total_done': total_done,
        'current_day': current_day,
        'start_date': start_date,
        'days_elapsed': days_elapsed
    })

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
