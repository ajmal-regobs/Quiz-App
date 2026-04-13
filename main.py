from db import init_db, init_attempts_db
from quiz import add_quiz, remove_quiz, list_quizzes, get_quiz
from attempt import add_attempt, remove_attempt, list_attempts


def print_menu():
    print("\n===== Quiz App =====")
    print("1. Add Quiz")
    print("2. Remove Quiz")
    print("3. List Quizzes")
    print("4. View Quiz")
    print("5. Add Attempt")
    print("6. Remove Attempt")
    print("7. List Attempts")
    print("8. Exit")
    print("====================")


def handle_add_quiz():
    title = input("Quiz title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return

    description = input("Quiz description (optional): ").strip()

    questions = []
    print("Add questions (type 'done' to finish):\n")

    while True:
        question_text = input(f"Question {len(questions) + 1} (or 'done'): ").strip()
        if question_text.lower() == "done":
            break

        option_a = input("  Option A: ").strip()
        option_b = input("  Option B: ").strip()
        option_c = input("  Option C: ").strip()
        option_d = input("  Option D: ").strip()

        correct = input("  Correct option (a/b/c/d): ").strip().lower()
        while correct not in ("a", "b", "c", "d"):
            correct = input("  Invalid. Enter correct option (a/b/c/d): ").strip().lower()

        questions.append({
            "question_text": question_text,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "correct_option": correct,
        })
        print()

    if not questions:
        print("No questions added. Quiz not created.")
        return

    quiz_id = add_quiz(title, description, questions)
    print(f"\nQuiz created with ID: {quiz_id}")


def handle_remove_quiz():
    try:
        quiz_id = int(input("Enter quiz ID to remove: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    if remove_quiz(quiz_id):
        print(f"Quiz {quiz_id} removed.")
    else:
        print(f"Quiz {quiz_id} not found.")


def handle_list_quizzes():
    quizzes = list_quizzes()
    if not quizzes:
        print("No quizzes found.")
        return

    print(f"\n{'ID':<5} {'Title':<30} {'Created At'}")
    print("-" * 60)
    for q in quizzes:
        print(f"{q['id']:<5} {q['title']:<30} {q['created_at']}")


def handle_view_quiz():
    try:
        quiz_id = int(input("Enter quiz ID to view: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    quiz = get_quiz(quiz_id)
    if not quiz:
        print(f"Quiz {quiz_id} not found.")
        return

    print(f"\n--- {quiz['title']} ---")
    if quiz["description"]:
        print(f"Description: {quiz['description']}")
    print(f"Created: {quiz['created_at']}")
    print(f"Questions: {len(quiz['questions'])}\n")

    for i, q in enumerate(quiz["questions"], 1):
        print(f"  Q{i}. {q['question_text']}")
        print(f"      A) {q['option_a']}")
        print(f"      B) {q['option_b']}")
        print(f"      C) {q['option_c']}")
        print(f"      D) {q['option_d']}")
        print(f"      Answer: {q['correct_option'].upper()}\n")


def handle_add_attempt():
    try:
        quiz_id = int(input("Enter quiz ID to attempt: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    quiz = get_quiz(quiz_id)
    if not quiz:
        print(f"Quiz {quiz_id} not found.")
        return

    player_name = input("Player name: ").strip()
    if not player_name:
        print("Name cannot be empty.")
        return

    print(f"\n--- {quiz['title']} ---\n")
    answers = []
    for i, q in enumerate(quiz["questions"], 1):
        print(f"  Q{i}. {q['question_text']}")
        print(f"      A) {q['option_a']}")
        print(f"      B) {q['option_b']}")
        print(f"      C) {q['option_c']}")
        print(f"      D) {q['option_d']}")
        ans = input("  Your answer (a/b/c/d): ").strip().lower()
        while ans not in ("a", "b", "c", "d"):
            ans = input("  Invalid. Enter (a/b/c/d): ").strip().lower()
        answers.append({"question_id": q["id"], "selected_option": ans})
        print()

    result = add_attempt(quiz_id, player_name, answers)
    print(f"Attempt recorded! Score: {result['score']}/{result['total']}")


def handle_remove_attempt():
    try:
        attempt_id = int(input("Enter attempt ID to remove: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    if remove_attempt(attempt_id):
        print(f"Attempt {attempt_id} removed.")
    else:
        print(f"Attempt {attempt_id} not found.")


def handle_list_attempts():
    filter_input = input("Filter by quiz ID (or press Enter for all): ").strip()
    quiz_id = None
    if filter_input:
        try:
            quiz_id = int(filter_input)
        except ValueError:
            print("Invalid ID.")
            return

    attempts = list_attempts(quiz_id)
    if not attempts:
        print("No attempts found.")
        return

    print(f"\n{'ID':<5} {'Quiz':<20} {'Player':<15} {'Score':<10} {'Date'}")
    print("-" * 70)
    for a in attempts:
        print(f"{a['id']:<5} {a['quiz_title']:<20} {a['player_name']:<15} {a['score']}/{a['total']:<7} {a['attempted_at']}")


def main():
    init_db()
    init_attempts_db()
    print("Databases initialized.")

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            handle_add_quiz()
        elif choice == "2":
            handle_remove_quiz()
        elif choice == "3":
            handle_list_quizzes()
        elif choice == "4":
            handle_view_quiz()
        elif choice == "5":
            handle_add_attempt()
        elif choice == "6":
            handle_remove_attempt()
        elif choice == "7":
            handle_list_attempts()
        elif choice == "8":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
