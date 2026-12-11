"""Defines the Question class used by the quiz system."""


class Question:
    """A single multiple-choice quiz question.

    A Question cannot be changed after it is created. To edit a question,
    the QuestionManager replaces it with a new Question object. This keeps
    each question's hash value stable, so questions are safe to use in
    sets and as dictionary keys.
    """

    VALID_OPTION_KEYS = frozenset({"a", "b", "c", "d"})
    MIN_MARKS_PER_ANSWER = 1
    MAX_MARKS_PER_ANSWER = 5

    def __init__(self, text, options, answers, marks_per_answer, topic, last_attempt):
        """Create a validated Question.

        :param text: the question text (non-empty string)
        :param options: dict mapping each of "a", "b", "c", "d" to a string
        :param answers: non-empty set of correct option keys
        :param marks_per_answer: int from 1 to 5
        :param topic: the topic (non-empty string)
        :param last_attempt: True if last answered correctly, otherwise False
        :raises TypeError: if an argument has the wrong type
        :raises ValueError: if an argument has an invalid value
        """
        self.__text = self.__validate_non_empty_string(text, "text")
        self.__options = self.__validate_options(options)
        self.__answers = self.__validate_answers(answers, self.__options)
        self.__marks_per_answer = self.__validate_marks_per_answer(marks_per_answer)
        self.__topic = self.__validate_non_empty_string(topic, "topic")
        self.__last_attempt = self.__validate_last_attempt(last_attempt)

    # ---------- Validation helpers (private) ----------

    @staticmethod
    def __validate_non_empty_string(value, field_name):
        """Return value if it is a non-empty string, otherwise raise an error."""
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be a string")
        if value.strip() == "":
            raise ValueError(f"{field_name} must not be empty")
        return value

    @staticmethod
    def __validate_options(options):
        """Return a sorted copy of options if they are exactly a-d mapped to strings."""
        if not isinstance(options, dict):
            raise TypeError("options must be a dictionary")
        if set(options.keys()) != Question.VALID_OPTION_KEYS:
            raise ValueError('options must have exactly the keys "a", "b", "c" and "d"')
        for key, value in options.items():
            if not isinstance(value, str):
                raise TypeError(f"option {key!r} must be a string")
        return {key: options[key] for key in sorted(options)}

    @staticmethod
    def __validate_answers(answers, options):
        """Return a copy of answers if it is a non-empty set of option keys."""
        if not isinstance(answers, set):
            raise TypeError("answers must be a set")
        if len(answers) == 0:
            raise ValueError("there must be at least one answer")
        for answer in answers:
            if answer not in options:
                raise ValueError(f"answer {answer!r} is not one of the options")
        return set(answers)

    @staticmethod
    def __validate_marks_per_answer(marks_per_answer):
        """Return marks_per_answer if it is an int from 1 to 5."""
        # bool is a subclass of int, so it is rejected explicitly
        if isinstance(marks_per_answer, bool) or not isinstance(marks_per_answer, int):
            raise TypeError("marks_per_answer must be an integer")
        if not (Question.MIN_MARKS_PER_ANSWER <= marks_per_answer
                <= Question.MAX_MARKS_PER_ANSWER):
            raise ValueError("marks_per_answer must be from 1 to 5")
        return marks_per_answer

    @staticmethod
    def __validate_last_attempt(last_attempt):
        """Return last_attempt if it is a bool."""
        if not isinstance(last_attempt, bool):
            raise TypeError("last_attempt must be a boolean")
        return last_attempt

    # ---------- Accessors ----------

    def get_text(self):
        """Return the question text."""
        return self.__text

    def get_options(self):
        """Return a copy of the options so the original cannot be changed."""
        return dict(self.__options)

    def get_answers(self):
        """Return a copy of the answers so the original cannot be changed."""
        return set(self.__answers)

    def get_marks_per_answer(self):
        """Return the marks awarded per correct answer."""
        return self.__marks_per_answer

    def get_topic(self):
        """Return the topic."""
        return self.__topic

    def get_last_attempt(self):
        """Return True if last answered correctly, otherwise False."""
        return self.__last_attempt

    def get_total_marks(self):
        """Return marks_per_answer multiplied by the number of answers."""
        return self.__marks_per_answer * len(self.__answers)

    # ---------- String representations ----------

    def __format_answers(self):
        """Return the answers as a set-style string in sorted (repeatable) order."""
        return "{" + ", ".join(repr(answer) for answer in sorted(self.__answers)) + "}"

    def __str__(self):
        """Return e.g. "What is 1+1?,{'a': '11', ...},{'b'},1,Maths,False"."""
        return (f"{self.__text},{self.__options},{self.__format_answers()},"
                f"{self.__marks_per_answer},{self.__topic},{self.__last_attempt}")

    def __repr__(self):
        """Return a string that could be used to recreate this Question."""
        return (f"Question({self.__text!r}, {self.__options!r}, "
                f"{self.__format_answers()}, {self.__marks_per_answer!r}, "
                f"{self.__topic!r}, {self.__last_attempt!r})")

    # ---------- Equality and hashing ----------

    def __key(self):
        """Return a hashable tuple of every attribute, used by __eq__ and __hash__."""
        return (self.__text, tuple(sorted(self.__options.items())),
                frozenset(self.__answers), self.__marks_per_answer,
                self.__topic, self.__last_attempt)

    def __eq__(self, other):
        """Return True if other is a Question with identical details."""
        if not isinstance(other, Question):
            return False
        return self.__key() == other.__key()

    def __hash__(self):
        """Return a hash consistent with __eq__."""
        return hash(self.__key())