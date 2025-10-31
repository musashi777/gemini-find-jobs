import sqlite3
import json
from pathlib import Path

DB_FILE = Path.home() / "ftcli_data.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    conn = get_db_connection()
    with conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE,
                extracted_text TEXT NOT NULL, skills_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
    conn.close()

def create_profile(name: str, text: str, skills: dict) -> int:
    conn = get_db_connection()
    skills_str = json.dumps(skills) if skills else None
    with conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO profiles (name, extracted_text, skills_json) VALUES (?, ?, ?)", (name, text, skills_str))
        profile_id = cursor.lastrowid
    conn.close()
    return profile_id

def list_all_profiles() -> list:
    conn = get_db_connection()
    profiles = conn.execute("SELECT id, name, created_at FROM profiles ORDER BY id").fetchall()
    conn.close()
    return profiles

def get_profile_by_id(profile_id: int) -> sqlite3.Row:
    conn = get_db_connection()
    profile = conn.execute("SELECT * FROM profiles WHERE id = ?", (profile_id,)).fetchone()
    conn.close()
    return profile
