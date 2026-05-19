import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE_PATH = os.getenv("DATABASE_URL", "speech_transcriber.db")


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create transcriptions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transcriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            transcript TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def create_user(username, email, password):
    """Create a new user with hashed password."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        password_hash = generate_password_hash(password)
        
        cursor.execute("""
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
        """, (username, email, password_hash))
        
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        return {"id": user_id, "username": username, "email": email}
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            raise ValueError("Username already exists")
        elif "email" in str(e):
            raise ValueError("Email already exists")
        raise


def get_user_by_username(username):
    """Get user by username."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None


def get_user_by_email(email):
    """Get user by email."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None


def get_user_by_id(user_id):
    """Get user by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, username, email, created_at FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None


def verify_password(password, password_hash):
    """Verify a password against its hash."""
    return check_password_hash(password_hash, password)


def create_transcription(user_id, filename, transcript):
    """Create a new transcription record."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO transcriptions (user_id, filename, transcript)
            VALUES (?, ?, ?)
        """, (user_id, filename, transcript))
        
        conn.commit()
        transcription_id = cursor.lastrowid
        conn.close()
        
        return {"id": transcription_id, "user_id": user_id, "filename": filename}
    except Exception as e:
        raise Exception(f"Failed to create transcription: {str(e)}")


def get_transcriptions_by_user(user_id, limit=50):
    """Get all transcriptions for a user."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, user_id, filename, transcript, created_at, updated_at
        FROM transcriptions
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit))
    
    transcriptions = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return transcriptions


def get_transcription_by_id(transcription_id, user_id):
    """Get a specific transcription for a user."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, user_id, filename, transcript, created_at, updated_at
        FROM transcriptions
        WHERE id = ? AND user_id = ?
    """, (transcription_id, user_id))
    
    transcription = cursor.fetchone()
    conn.close()
    
    return dict(transcription) if transcription else None


def update_transcription(transcription_id, user_id, transcript):
    """Update a transcription's text."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE transcriptions
            SET transcript = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
        """, (transcript, transcription_id, user_id))
        
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        
        if affected_rows == 0:
            return None
        return {"id": transcription_id, "updated_at": datetime.now().isoformat()}
    except Exception as e:
        raise Exception(f"Failed to update transcription: {str(e)}")


def delete_transcription(transcription_id, user_id):
    """Delete a transcription."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM transcriptions
            WHERE id = ? AND user_id = ?
        """, (transcription_id, user_id))
        
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        
        return affected_rows > 0
    except Exception as e:
        raise Exception(f"Failed to delete transcription: {str(e)}")
