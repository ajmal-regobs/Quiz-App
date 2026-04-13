from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from db import init_db, init_attempts_db
from quiz import add_quiz, remove_quiz, list_quizzes, get_quiz
from attempt import add_attempt, remove_attempt, list_attempts

app = FastAPI(title="Quiz App")


class QuestionInput(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str


class AnswerInput(BaseModel):
    question_id: int
    selected_option: str


class AttemptInput(BaseModel):
    quiz_id: int
    player_name: str
    answers: list[AnswerInput]


class QuizInput(BaseModel):
    title: str
    description: str = ""
    questions: list[QuestionInput]


@app.on_event("startup")
def startup():
    init_db()
    init_attempts_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/quizzes")
def create_quiz(quiz: QuizInput):
    quiz_id = add_quiz(
        quiz.title,
        quiz.description,
        [q.model_dump() for q in quiz.questions],
    )
    return {"id": quiz_id, "message": "Quiz created"}


@app.delete("/quizzes/{quiz_id}")
def delete_quiz(quiz_id: int):
    if not remove_quiz(quiz_id):
        raise HTTPException(status_code=404, detail="Quiz not found")
    return {"message": "Quiz removed"}


@app.get("/quizzes")
def quizzes():
    return list_quizzes()


@app.get("/quizzes/{quiz_id}")
def quiz_detail(quiz_id: int):
    quiz = get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@app.post("/attempts")
def create_attempt(attempt: AttemptInput):
    result = add_attempt(
        attempt.quiz_id,
        attempt.player_name,
        [a.model_dump() for a in attempt.answers],
    )
    if not result:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return result


@app.delete("/attempts/{attempt_id}")
def delete_attempt(attempt_id: int):
    if not remove_attempt(attempt_id):
        raise HTTPException(status_code=404, detail="Attempt not found")
    return {"message": "Attempt removed"}


@app.get("/attempts")
def attempts(quiz_id: int | None = Query(default=None)):
    return list_attempts(quiz_id)
