# CSC1034 Assessment 2 – Quiz System

A simple quiz system made of two classes, `Question` and `QuestionManager`.
They are building blocks for an application, so there is no user interface.

## Files

| File | Purpose |
|------|---------|
| `question.py` | `Question` class – one multiple-choice question |
| `question_manager.py` | `QuestionManager` class – stores, edits, searches and saves questions |
| `test_quiz_system.py` | pytest tests for both classes |
| `questions.csv` | Sample test data used by the tests |
| `.gitignore` | Stops cache files being committed |

## Requirements

- Python 3.10 or later
- pytest (`pip install pytest`)

## Running the tests

From the project folder:    pytest -v

All 57 tests should pass. They cover:

- **Normal cases** – getters, total marks, string formats, equality, searching, statistics, saving and loading
- **Boundary cases** – marks per answer of 1 and 5 (allowed) and 0 and 6 (rejected); a topic reaching exactly 20 marks (allowed) and 21 (rejected)
- **Exceptional cases** – wrong types, empty values, invalid options or answers, duplicate texts, missing questions, missing files and invalid CSV data

## Example usage

    from question import Question
    from question_manager import QuestionManager

    manager = QuestionManager()
    manager.load_from_file("questions.csv")
    manager.add_question(Question("What is 2+2?", {"a": "3", "b": "4", "c": "5", "d": "22"},
                                  {"b"}, 1, "Maths", False))
    print(manager.get_total_marks_per_topic(["Maths", "Art"]))   # {'Maths': 8, 'Art': 0}
    manager.save_to_file("questions.csv")

## Design decisions

- **Privacy:** every instance variable is private (double underscore) and is read only through accessor methods. `get_options()`, `get_answers()` and `get_questions()` return copies, so callers cannot change an object's internal data.
- **Validation:** the `Question` constructor checks every argument and raises `TypeError` for a wrong type and `ValueError` for an invalid value. Examples are exactly four options (`a`–`d`), at least one answer, answers that must be option keys, and marks per answer from 1 to 5. `bool` is rejected where an `int` is expected.
- **Immutable questions:** a `Question` cannot be changed after it is created. Editing is done by `QuestionManager.edit_question()`, which replaces the old object with a new one. This keeps `__hash__` stable and consistent with `__eq__`, and means every question in the system has passed validation.
- **Manager rules:** `QuestionManager` rejects duplicate question texts and stops the total marks of any topic going over 20. These rules are checked when adding, editing, loading, and when creating a manager from a list.
- **Safe loading:** `load_from_file()` reads and checks the whole file before changing anything. If any row is invalid, no questions from that file are added.
- **Error handling:** methods raise clear exceptions rather than failing silently, so an application built on these classes can decide how to respond.

## CSV format

    text,a,b,c,d,answers,marks_per_answer,topic,last_attempt
    Which of these are prime numbers?,2,4,7,9,a;c,2,Maths,True

Multiple answers are separated by `;`. `last_attempt` is `True` or `False`.

## Version control

The project was developed incrementally with Git: templates first, then the `Question` class, the `QuestionManager` class, tests and test data, and finally documentation. Use `git log` to see the history.