"""Tests for the Question and QuestionManager classes.

Run with: pytest -v
Covers normal cases, boundary conditions and exceptional cases.
"""

import os

import pytest

from question import Question
from question_manager import QuestionManager

DATA_FILE = os.path.join(os.path.dirname(__file__), "questions.csv")
OPTIONS = {"a": "11", "b": "2", "c": "1", "d": "10"}


def make_question(text="What is 1+1?", answers=None, marks=1, topic="Maths",
                  last_attempt=False):
    """Build a valid Question, changing only the fields that are passed in."""
    if answers is None:
        answers = {"b"}
    return Question(text, dict(OPTIONS), answers, marks, topic, last_attempt)


@pytest.fixture
def manager():
    """A manager with three Maths questions (9 marks) and one History question (3 marks)."""
    return QuestionManager([
        make_question("Q1", {"a"}, 1, "Maths", True),        # 1 mark
        make_question("Q2", {"a", "b"}, 2, "Maths", False),  # 4 marks
        make_question("Q3", {"c"}, 4, "Maths", True),        # 4 marks
        make_question("Q4", {"d"}, 3, "History", False),     # 3 marks
    ])


# ======================= Question: normal cases =======================

def test_question_getters_return_constructor_values():
    question = make_question()
    assert question.get_text() == "What is 1+1?"
    assert question.get_options() == OPTIONS
    assert question.get_answers() == {"b"}
    assert question.get_marks_per_answer() == 1
    assert question.get_topic() == "Maths"
    assert question.get_last_attempt() is False


def test_question_total_marks_is_marks_times_number_of_answers():
    assert make_question().get_total_marks() == 1
    assert make_question(answers={"a", "b", "c"}, marks=5).get_total_marks() == 15


def test_question_str_matches_specification():
    expected = "What is 1+1?,{'a': '11', 'b': '2', 'c': '1', 'd': '10'},{'b'},1,Maths,False"
    assert str(make_question()) == expected


def test_question_repr():
    expected = ("Question('What is 1+1?', {'a': '11', 'b': '2', 'c': '1', 'd': '10'}, "
                "{'b'}, 1, 'Maths', False)")
    assert repr(make_question()) == expected


def test_equal_questions_are_equal_and_have_same_hash():
    assert make_question() == make_question()
    assert hash(make_question()) == hash(make_question())


def test_different_questions_are_not_equal():
    assert make_question() != make_question(last_attempt=True)
    assert make_question() != "What is 1+1?"


def test_question_getters_return_copies():
    question = make_question()
    question.get_options()["a"] = "changed"
    question.get_answers().add("c")
    assert question.get_options()["a"] == "11"
    assert question.get_answers() == {"b"}


# ======================= Question: boundary cases =======================

@pytest.mark.parametrize("marks", [1, 5])
def test_marks_per_answer_boundaries_accepted(marks):
    assert make_question(marks=marks).get_marks_per_answer() == marks


@pytest.mark.parametrize("marks", [0, 6])
def test_marks_per_answer_just_outside_boundaries_rejected(marks):
    with pytest.raises(ValueError):
        make_question(marks=marks)


def test_all_four_options_can_be_answers():
    assert make_question(answers={"a", "b", "c", "d"}).get_total_marks() == 4


# ======================= Question: exceptional cases =======================

@pytest.mark.parametrize("args, error", [
    (("", OPTIONS, {"b"}, 1, "Maths", False), ValueError),               # empty text
    ((5, OPTIONS, {"b"}, 1, "Maths", False), TypeError),                 # text not str
    (("Q", ["a", "b"], {"b"}, 1, "Maths", False), TypeError),            # options not dict
    (("Q", {"a": "1", "b": "2", "c": "3"}, {"b"}, 1, "Maths", False), ValueError),  # 3 options
    (("Q", {**OPTIONS, "e": "5"}, {"b"}, 1, "Maths", False), ValueError),  # 5 options
    (("Q", {**OPTIONS, "a": 11}, {"b"}, 1, "Maths", False), TypeError),  # option value not str
    (("Q", OPTIONS, set(), 1, "Maths", False), ValueError),              # no answers
    (("Q", OPTIONS, ["b"], 1, "Maths", False), TypeError),               # answers not set
    (("Q", OPTIONS, {"e"}, 1, "Maths", False), ValueError),              # answer not an option
    (("Q", OPTIONS, {"b"}, "1", "Maths", False), TypeError),             # marks not int
    (("Q", OPTIONS, {"b"}, True, "Maths", False), TypeError),            # marks is bool
    (("Q", OPTIONS, {"b"}, 1, "", False), ValueError),                   # empty topic
    (("Q", OPTIONS, {"b"}, 1, "Maths", "False"), TypeError),             # last_attempt not bool
])
def test_invalid_question_arguments_raise(args, error):
    with pytest.raises(error):
        Question(*args)


# ======================= QuestionManager: construction =======================

def test_manager_starts_empty_when_no_questions_given():
    assert QuestionManager().get_questions() == []


def test_manager_accepts_list_of_questions(manager):
    texts = [question.get_text() for question in manager.get_questions()]
    assert texts == ["Q1", "Q2", "Q3", "Q4"]


@pytest.mark.parametrize("bad_questions, error", [
    ("not a list", TypeError),
    ([1, 2], TypeError),
    ([make_question(), make_question()], ValueError),  # duplicate text
])
def test_manager_rejects_invalid_initial_questions(bad_questions, error):
    with pytest.raises(error):
        QuestionManager(bad_questions)


def test_get_questions_returns_a_copy(manager):
    manager.get_questions().clear()
    assert len(manager.get_questions()) == 4


def test_manager_str_and_repr(manager):
    assert str(manager).startswith("QuestionManager with 4 question(s):")
    assert repr(manager).startswith("QuestionManager([Question('Q1'")


# ======================= QuestionManager: add =======================

def test_add_question(manager):
    manager.add_question(make_question("Q5", topic="Art"))
    assert manager.search_by_text("Q5") == [make_question("Q5", topic="Art")]


def test_add_duplicate_text_rejected(manager):
    with pytest.raises(ValueError):
        manager.add_question(make_question("Q1", topic="Art"))


def test_add_non_question_rejected(manager):
    with pytest.raises(TypeError):
        manager.add_question("Q5")


def test_topic_can_reach_exactly_20_marks_but_not_more():
    quiz = QuestionManager()
    quiz.add_question(make_question("Big", {"a", "b", "c", "d"}, 5))  # 20 marks: allowed
    with pytest.raises(ValueError):
        quiz.add_question(make_question("Extra", {"a"}, 1))            # 21 marks: rejected
    quiz.add_question(make_question("Other topic", {"a"}, 1, "History"))  # other topic is fine
    assert len(quiz.get_questions()) == 2


# ======================= QuestionManager: remove =======================

def test_remove_question(manager):
    manager.remove_question(make_question("Q1", {"a"}, 1, "Maths", True))
    assert manager.search_by_text("Q1") == []


def test_remove_missing_question_rejected(manager):
    with pytest.raises(ValueError):
        manager.remove_question(make_question("Not there"))


def test_remove_non_question_rejected(manager):
    with pytest.raises(TypeError):
        manager.remove_question("Q1")


# ======================= QuestionManager: edit =======================

def test_edit_question_replaces_in_same_position(manager):
    old = make_question("Q1", {"a"}, 1, "Maths", True)
    new = make_question("Q1 edited", {"b"}, 2, "Maths", False)
    manager.edit_question(old, new)
    assert manager.get_questions()[0] == new


def test_edit_can_keep_same_text(manager):
    old = make_question("Q1", {"a"}, 1, "Maths", True)
    new = make_question("Q1", {"a"}, 1, "Maths", False)
    manager.edit_question(old, new)
    assert manager.search_by_text("Q1") == [new]


def test_edit_to_another_questions_text_rejected(manager):
    old = make_question("Q1", {"a"}, 1, "Maths", True)
    with pytest.raises(ValueError):
        manager.edit_question(old, make_question("Q2"))


def test_edit_missing_question_rejected(manager):
    with pytest.raises(ValueError):
        manager.edit_question(make_question("Not there"), make_question("New"))


def test_edit_topic_marks_boundary(manager):
    old = make_question("Q1", {"a"}, 1, "Maths", True)
    too_big = make_question("Q1", {"a", "b", "c", "d"}, 4)    # Maths would be 8 + 16 = 24
    with pytest.raises(ValueError):
        manager.edit_question(old, too_big)
    just_fits = make_question("Q1", {"a", "b", "c", "d"}, 3)  # Maths would be 8 + 12 = 20
    manager.edit_question(old, just_fits)
    assert manager.get_total_marks_per_topic(["Maths"]) == {"Maths": 20}


def test_edit_with_non_question_rejected(manager):
    with pytest.raises(TypeError):
        manager.edit_question("Q1", make_question("New"))


# ======================= QuestionManager: searching =======================

def test_search_by_text(manager):
    assert [q.get_text() for q in manager.search_by_text("Q2")] == ["Q2"]
    assert manager.search_by_text("q2") == []  # must match completely
    with pytest.raises(TypeError):
        manager.search_by_text(2)


def test_search_by_total_marks(manager):
    assert [q.get_text() for q in manager.search_by_total_marks(4)] == ["Q2", "Q3"]
    assert manager.search_by_total_marks(99) == []
    with pytest.raises(TypeError):
        manager.search_by_total_marks("4")
    with pytest.raises(TypeError):
        manager.search_by_total_marks(True)


def test_get_questions_by_topic_and_last_attempt(manager):
    result = manager.get_questions_by_topic_and_last_attempt("Maths", True)
    assert [q.get_text() for q in result] == ["Q1", "Q3"]
    assert manager.get_questions_by_topic_and_last_attempt("Art", True) == []
    with pytest.raises(TypeError):
        manager.get_questions_by_topic_and_last_attempt(1, True)
    with pytest.raises(TypeError):
        manager.get_questions_by_topic_and_last_attempt("Maths", "True")


# ======================= QuestionManager: statistics =======================

def test_get_category_count_per_topic(manager):
    assert manager.get_category_count_per_topic() == {"Maths": 3, "History": 1}
    assert QuestionManager().get_category_count_per_topic() == {}


def test_get_total_marks_per_topic(manager):
    result = manager.get_total_marks_per_topic(["Maths", "History", "Art"])
    assert result == {"Maths": 9, "History": 3, "Art": 0}
    assert manager.get_total_marks_per_topic([]) == {}
    with pytest.raises(TypeError):
        manager.get_total_marks_per_topic("Maths")
    with pytest.raises(TypeError):
        manager.get_total_marks_per_topic([1])


def test_get_last_attempt_count_per_topic(manager):
    expected = {"Maths": {True: 2, False: 1}, "History": {False: 1}}
    assert manager.get_last_attempt_count_per_topic() == expected


# ======================= QuestionManager: files =======================

def test_save_then_load_gives_same_questions(manager, tmp_path):
    file_name = tmp_path / "saved.csv"
    manager.save_to_file(file_name)
    loaded = QuestionManager()
    loaded.load_from_file(file_name)
    assert loaded.get_questions() == manager.get_questions()


def test_load_sample_data_file():
    quiz = QuestionManager()
    quiz.load_from_file(DATA_FILE)
    assert quiz.get_category_count_per_topic() == {"Maths": 3, "History": 2, "Science": 1}
    assert quiz.search_by_text("Which of these are prime numbers?")[0].get_answers() == {"a", "c"}


def test_load_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        QuestionManager().load_from_file("does_not_exist.csv")


def test_load_file_with_wrong_header_raises(tmp_path):
    file_name = tmp_path / "bad.csv"
    file_name.write_text("wrong,header\n")
    with pytest.raises(ValueError):
        QuestionManager().load_from_file(file_name)


def test_load_invalid_row_adds_nothing(manager, tmp_path):
    file_name = tmp_path / "bad_row.csv"
    file_name.write_text(",".join(QuestionManager.CSV_HEADER) + "\n"
                         "Bad,1,2,3,4,a,9,Maths,True\n")  # 9 marks is invalid
    with pytest.raises(ValueError):
        manager.load_from_file(file_name)
    assert len(manager.get_questions()) == 4


def test_load_with_duplicate_undoes_partial_load(manager, tmp_path):
    file_name = tmp_path / "duplicate.csv"
    file_name.write_text(",".join(QuestionManager.CSV_HEADER) + "\n"
                         "New,1,2,3,4,a,1,Art,True\n"
                         "Q1,1,2,3,4,a,1,Art,True\n")  # Q1 already exists
    with pytest.raises(ValueError):
        manager.load_from_file(file_name)
    assert len(manager.get_questions()) == 4