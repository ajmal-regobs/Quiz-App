import os
import psycopg2


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        dbname=os.getenv("POSTGRES_DB", "quiz_app"),
    )


def get_attempts_connection():
    return psycopg2.connect(
        host=os.getenv("ATTEMPTS_POSTGRES_HOST", "localhost"),
        port=os.getenv("ATTEMPTS_POSTGRES_PORT", "5432"),
        user=os.getenv("ATTEMPTS_POSTGRES_USER", "postgres"),
        password=os.getenv("ATTEMPTS_POSTGRES_PASSWORD", "postgres"),
        dbname=os.getenv("ATTEMPTS_POSTGRES_DB", "quiz_app_attempts"),
    )


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS quizzes (
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id SERIAL PRIMARY KEY,
            quiz_id INTEGER REFERENCES quizzes(id) ON DELETE CASCADE,
            question_text TEXT NOT NULL,
            option_a VARCHAR(255) NOT NULL,
            option_b VARCHAR(255) NOT NULL,
            option_c VARCHAR(255) NOT NULL,
            option_d VARCHAR(255) NOT NULL,
            correct_option CHAR(1) NOT NULL CHECK (correct_option IN ('a', 'b', 'c', 'd'))
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


def init_attempts_db():
    conn = get_attempts_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id SERIAL PRIMARY KEY,
            quiz_id INTEGER NOT NULL,
            player_name VARCHAR(255) NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attempt_answers (
            id SERIAL PRIMARY KEY,
            attempt_id INTEGER REFERENCES attempts(id) ON DELETE CASCADE,
            question_id INTEGER NOT NULL,
            selected_option CHAR(1) NOT NULL CHECK (selected_option IN ('a', 'b', 'c', 'd')),
            is_correct BOOLEAN NOT NULL
        );
    """)
    conn.commit()
    cur.close()
    conn.close()
