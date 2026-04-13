from db import get_connection


def add_quiz(title, description, questions):
    """Add a quiz with its questions.

    Args:
        title: Quiz title.
        description: Quiz description.
        questions: List of dicts with keys:
            question_text, option_a, option_b, option_c, option_d, correct_option
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO quizzes (title, description) VALUES (%s, %s) RETURNING id",
        (title, description),
    )
    quiz_id = cur.fetchone()[0]

    for q in questions:
        cur.execute(
            """INSERT INTO questions
               (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (
                quiz_id,
                q["question_text"],
                q["option_a"],
                q["option_b"],
                q["option_c"],
                q["option_d"],
                q["correct_option"],
            ),
        )

    conn.commit()
    cur.close()
    conn.close()
    return quiz_id


def remove_quiz(quiz_id):
    """Remove a quiz by ID. Returns True if deleted, False if not found."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM quizzes WHERE id = %s", (quiz_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return deleted


def list_quizzes():
    """Return all quizzes as a list of dicts."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, created_at FROM quizzes ORDER BY created_at DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {"id": r[0], "title": r[1], "description": r[2], "created_at": r[3]}
        for r in rows
    ]


def get_quiz(quiz_id):
    """Get a quiz with its questions."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, created_at FROM quizzes WHERE id = %s", (quiz_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return None

    quiz = {"id": row[0], "title": row[1], "description": row[2], "created_at": row[3]}

    cur.execute(
        """SELECT id, question_text, option_a, option_b, option_c, option_d, correct_option
           FROM questions WHERE quiz_id = %s ORDER BY id""",
        (quiz_id,),
    )
    quiz["questions"] = [
        {
            "id": q[0],
            "question_text": q[1],
            "option_a": q[2],
            "option_b": q[3],
            "option_c": q[4],
            "option_d": q[5],
            "correct_option": q[6],
        }
        for q in cur.fetchall()
    ]

    cur.close()
    conn.close()
    return quiz
