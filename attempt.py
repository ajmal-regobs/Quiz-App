from db import get_connection, get_attempts_connection


def add_attempt(quiz_id, player_name, answers):
    """Add a quiz attempt.

    Args:
        quiz_id: ID of the quiz being attempted.
        player_name: Name of the player.
        answers: List of dicts with keys: question_id, selected_option
    Returns:
        Dict with attempt id, score, and total.
    """
    # Fetch correct answers from quiz DB
    quiz_conn = get_connection()
    quiz_cur = quiz_conn.cursor()
    quiz_cur.execute(
        "SELECT id, correct_option FROM questions WHERE quiz_id = %s",
        (quiz_id,),
    )
    correct_map = {row[0]: row[1] for row in quiz_cur.fetchall()}
    quiz_cur.close()
    quiz_conn.close()

    if not correct_map:
        return None

    # Write attempt to attempts DB
    conn = get_attempts_connection()
    cur = conn.cursor()

    score = 0
    total = len(answers)

    cur.execute(
        "INSERT INTO attempts (quiz_id, player_name, score, total) VALUES (%s, %s, %s, %s) RETURNING id",
        (quiz_id, player_name, 0, total),
    )
    attempt_id = cur.fetchone()[0]

    for ans in answers:
        qid = ans["question_id"]
        selected = ans["selected_option"]
        is_correct = correct_map.get(qid) == selected
        if is_correct:
            score += 1
        cur.execute(
            """INSERT INTO attempt_answers (attempt_id, question_id, selected_option, is_correct)
               VALUES (%s, %s, %s, %s)""",
            (attempt_id, qid, selected, is_correct),
        )

    cur.execute("UPDATE attempts SET score = %s WHERE id = %s", (score, attempt_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"id": attempt_id, "score": score, "total": total}


def remove_attempt(attempt_id):
    """Remove an attempt by ID. Returns True if deleted, False if not found."""
    conn = get_attempts_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM attempts WHERE id = %s", (attempt_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return deleted


def list_attempts(quiz_id=None):
    """Return attempts, optionally filtered by quiz_id."""
    # Fetch attempts from attempts DB
    conn = get_attempts_connection()
    cur = conn.cursor()
    if quiz_id:
        cur.execute(
            """SELECT id, quiz_id, player_name, score, total, attempted_at
               FROM attempts WHERE quiz_id = %s ORDER BY attempted_at DESC""",
            (quiz_id,),
        )
    else:
        cur.execute(
            """SELECT id, quiz_id, player_name, score, total, attempted_at
               FROM attempts ORDER BY attempted_at DESC"""
        )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # Fetch quiz titles from quiz DB
    quiz_ids = list({r[1] for r in rows})
    title_map = {}
    if quiz_ids:
        quiz_conn = get_connection()
        quiz_cur = quiz_conn.cursor()
        quiz_cur.execute(
            "SELECT id, title FROM quizzes WHERE id = ANY(%s)",
            (quiz_ids,),
        )
        title_map = {row[0]: row[1] for row in quiz_cur.fetchall()}
        quiz_cur.close()
        quiz_conn.close()

    return [
        {
            "id": r[0],
            "quiz_id": r[1],
            "quiz_title": title_map.get(r[1], "Unknown"),
            "player_name": r[2],
            "score": r[3],
            "total": r[4],
            "attempted_at": r[5],
        }
        for r in rows
    ]
