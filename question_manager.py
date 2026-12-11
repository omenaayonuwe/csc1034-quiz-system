"""Defines the QuestionManager class used by the quiz system."""

import csv

from question import Question


class QuestionManager:
    """Stores and manages a collection of Question objects.

    Rules enforced:
    * no two questions may have the same text
    * the total marks of all questions in one topic may not exceed 20
    """

    MAX_MARKS_PER_TOPIC = 20
    CSV_HEADER = ["text", "a", "b", "c", "d", "answers",
                  "marks_per_answer", "topic", "last_attempt"]
    ANSWER_SEPARATOR = ";"

    def __init__(self, questions=None):
        """Create a QuestionManager, optionally starting with a list of questions.

        :param questions: list of Question objects, or None for an empty manager
        :raises TypeError: if questions is not a list of Question objects
        :raises ValueError: if the questions break a rule (duplicate text,
            or more than 20 marks in one topic)
        """
        self.__questions = []
        if questions is None:
            return
        if not isinstance(questions, list):
            raise TypeError("questions must be a list of Question objects")
        # Adding one at a time means every rule is checked for every question
        for question in questions:
            self.add_question(question)

    # ---------- Private helpers ----------

    @staticmethod
    def __validate_question(question, name="question"):
        """Raise TypeError if question is not a Question object."""
        if not isinstance(question, Question):
            raise TypeError(f"{name} must be a Question object")

    def __text_exists(self, text, excluding=None):
        """Return True if a question other than excluding already has this text."""
        return any(question.get_text() == text
                   for question in self.__questions if question != excluding)

    def __topic_total(self, topic, excluding=None):
        """Return the total marks of a topic, ignoring the excluding question."""
        return sum(question.get_total_marks()
                   for question in self.__questions
                   if question.get_topic() == topic and question != excluding)

    def __check_topic_has_room(self, question, excluding=None):
        """Raise ValueError if adding question would take its topic over 20 marks."""
        new_total = (self.__topic_total(question.get_topic(), excluding)
                     + question.get_total_marks())
        if new_total > self.MAX_MARKS_PER_TOPIC:
            raise ValueError(
                f"topic {question.get_topic()!r} would have {new_total} marks; "
                f"the maximum is {self.MAX_MARKS_PER_TOPIC}")

    @staticmethod
    def __question_from_row(row):
        """Build a Question from one csv row (a dict of column name to string)."""
        if None in row or None in row.values():
            raise ValueError("csv row has missing or extra values")
        last_attempt_text = row["last_attempt"].strip()
        if last_attempt_text not in ("True", "False"):
            raise ValueError("last_attempt in csv must be True or False")
        return Question(
            row["text"],
            {key: row[key] for key in ("a", "b", "c", "d")},
            set(row["answers"].split(QuestionManager.ANSWER_SEPARATOR)),
            int(row["marks_per_answer"]),
            row["topic"],
            last_attempt_text == "True",
        )

    # ---------- Accessors and representations ----------

    def get_questions(self):
        """Return a copy of the list of questions so the original cannot be changed."""
        return list(self.__questions)

    def __str__(self):
        """Return a readable summary listing every question."""
        lines = [f"QuestionManager with {len(self.__questions)} question(s):"]
        lines.extend(str(question) for question in self.__questions)
        return "\n".join(lines)

    def __repr__(self):
        """Return a string that could be used to recreate this QuestionManager."""
        return f"QuestionManager({self.__questions!r})"

    # ---------- Add, remove and edit ----------

    def add_question(self, question):
        """Add a question if its text is new and its topic has enough marks left.

        :raises TypeError: if question is not a Question
        :raises ValueError: if the text is a duplicate or the topic would exceed 20 marks
        """
        self.__validate_question(question)
        if self.__text_exists(question.get_text()):
            raise ValueError(f"a question with text {question.get_text()!r} already exists")
        self.__check_topic_has_room(question)
        self.__questions.append(question)

    def remove_question(self, question):
        """Remove an existing question.

        :raises TypeError: if question is not a Question
        :raises ValueError: if the question is not in the manager
        """
        self.__validate_question(question)
        if question not in self.__questions:
            raise ValueError("question is not in the question manager")
        self.__questions.remove(question)

    def edit_question(self, old_question, new_question):
        """Replace old_question with new_question, keeping its position in the list.

        :raises TypeError: if either argument is not a Question
        :raises ValueError: if old_question is missing, new_question's text is used
            by another question, or the topic would exceed 20 marks
        """
        self.__validate_question(old_question, "old_question")
        self.__validate_question(new_question, "new_question")
        if old_question not in self.__questions:
            raise ValueError("old_question is not in the question manager")
        if self.__text_exists(new_question.get_text(), excluding=old_question):
            raise ValueError(f"a question with text {new_question.get_text()!r} already exists")
        self.__check_topic_has_room(new_question, excluding=old_question)
        index = self.__questions.index(old_question)
        self.__questions[index] = new_question

    # ---------- Searching ----------

    def search_by_text(self, text):
        """Return a list of questions whose text exactly matches text."""
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        return [question for question in self.__questions if question.get_text() == text]

    def search_by_total_marks(self, total_marks):
        """Return a list of questions whose total marks equal total_marks."""
        if isinstance(total_marks, bool) or not isinstance(total_marks, int):
            raise TypeError("total_marks must be an integer")
        return [question for question in self.__questions
                if question.get_total_marks() == total_marks]

    def get_questions_by_topic_and_last_attempt(self, topic, last_attempt):
        """Return a list of questions matching both topic and last_attempt."""
        if not isinstance(topic, str):
            raise TypeError("topic must be a string")
        if not isinstance(last_attempt, bool):
            raise TypeError("last_attempt must be a boolean")
        return [question for question in self.__questions
                if question.get_topic() == topic
                and question.get_last_attempt() == last_attempt]

    # ---------- Statistics ----------

    def get_category_count_per_topic(self):
        """Return a dict mapping each topic to its number of questions."""
        counts = {}
        for question in self.__questions:
            topic = question.get_topic()
            counts[topic] = counts.get(topic, 0) + 1
        return counts

    def get_total_marks_per_topic(self, topics):
        """Return a dict mapping each topic in topics to its total marks (0 if none)."""
        if not isinstance(topics, list):
            raise TypeError("topics must be a list of strings")
        totals = {}
        for topic in topics:
            if not isinstance(topic, str):
                raise TypeError("each topic must be a string")
            totals[topic] = self.__topic_total(topic)
        return totals

    def get_last_attempt_count_per_topic(self):
        """Return e.g. {"Maths": {True: 2, False: 1}, "History": {False: 3}}."""
        counts = {}
        for question in self.__questions:
            topic_counts = counts.setdefault(question.get_topic(), {})
            last_attempt = question.get_last_attempt()
            topic_counts[last_attempt] = topic_counts.get(last_attempt, 0) + 1
        return counts

    # ---------- File handling ----------

    def load_from_file(self, file_name):
        """Read questions from a csv file and add them to the manager.

        If any row is invalid, no questions from the file are added.
        :raises FileNotFoundError: if the file does not exist
        :raises ValueError: if the file's header or any row is invalid
        """
        loaded_questions = []
        with open(file_name, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames != self.CSV_HEADER:
                raise ValueError(f"csv header must be {','.join(self.CSV_HEADER)}")
            for row in reader:
                loaded_questions.append(self.__question_from_row(row))

        original_questions = list(self.__questions)
        try:
            for question in loaded_questions:
                self.add_question(question)
        except (TypeError, ValueError):
            self.__questions = original_questions  # undo partial load
            raise

    def save_to_file(self, file_name):
        """Write every question to a csv file, replacing any existing contents."""
        with open(file_name, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(self.CSV_HEADER)
            for question in self.__questions:
                options = question.get_options()
                writer.writerow([
                    question.get_text(),
                    options["a"], options["b"], options["c"], options["d"],
                    self.ANSWER_SEPARATOR.join(sorted(question.get_answers())),
                    question.get_marks_per_answer(),
                    question.get_topic(),
                    question.get_last_attempt(),
                ])