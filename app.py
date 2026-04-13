from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from db import init_db
from quiz import add_quiz, remove_quiz, list_quizzes, get_quiz

app = FastAPI(title="Quiz App")


class QuestionInput(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str


class QuizInput(BaseModel):
    title: str
    description: str = ""
    questions: list[QuestionInput]


@app.on_event("startup")
def startup():
    init_db()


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
