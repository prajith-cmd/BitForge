import sqlite3
import json
from datetime import datetime

DB_NAME = "bitforge.db"

def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS forms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            form_name TEXT NOT NULL UNIQUE,
            schema_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            form_id INTEGER NOT NULL,
            form_name TEXT NOT NULL,
            data_json TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (form_id) REFERENCES forms(id)
        )
    """)
    
    conn.commit()
    conn.close()

def get_connection():
    """Get database connection"""
    return sqlite3.connect(DB_NAME)

def create_form(form_name, schema):
    """Create a new form with its schema"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO forms (form_name, schema_json) VALUES (?, ?)",
            (form_name, json.dumps(schema))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False 
    finally:
        conn.close()

def get_all_forms():
    """Get all forms"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, form_name, schema_json FROM forms ORDER BY created_at DESC")
    forms = cursor.fetchall()
    conn.close()
    return forms

def get_form_by_id(form_id):
    """Get a form by its ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, form_name, schema_json FROM forms WHERE id = ?", (form_id,))
    form = cursor.fetchone()
    conn.close()
    return form

def submit_form_data(form_id, form_name, data):
    """Submit form data"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO submissions (form_id, form_name, data_json) VALUES (?, ?, ?)",
        (form_id, form_name, json.dumps(data))
    )
    conn.commit()
    conn.close()

def get_all_submissions():
    """Get all submissions"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, form_id, form_name, data_json, submitted_at 
        FROM submissions 
        ORDER BY submitted_at DESC
    """)
    submissions = cursor.fetchall()
    conn.close()
    return submissions

def get_submissions_by_form(form_id):
    """Get all submissions for a specific form"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, form_id, form_name, data_json, submitted_at 
        FROM submissions 
        WHERE form_id = ?
        ORDER BY submitted_at DESC
    """, (form_id,))
    submissions = cursor.fetchall()
    conn.close()
    return submissions
