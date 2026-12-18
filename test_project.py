import contextlib
import io
import json

import pytest

from cs50p_reviewer.project import (
    QUESTIONS_FILE,
    calculate_score,
    check_answer,
    load_topics,
    mixed_questions,
    read_history,
    save_history,
)

TOPICS = load_topics()
QUESTIONS = [(t["id"], q) for t in TOPICS for q in t["questions"]]


def run(code):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(code, {})
    return out.getvalue().strip()


@pytest.mark.parametrize("topic,q", [x for x in QUESTIONS if x[1]["question"] == "What does this print?"])
def test_printed_answers_match_python(topic, q):
    assert run(q["code"]) == q["answer"]


@pytest.mark.parametrize("topic,q", [x for x in QUESTIONS if x[1]["question"] == "What happens when this runs?"])
def test_error_answers_match_python(topic, q):
    with pytest.raises(Exception) as info:
        run(q["code"])
    assert type(info.value).__name__ == q["answer"]


def test_every_question_is_complete():
    for topic, q in QUESTIONS:
        assert q["question"] and q["answer"] and q["explanation"], q
        if "options" in q:
            assert len(q["options"]) == 4, q
            assert len(set(q["options"])) == 4, q
            assert q["answer"] in q["options"], q


def test_no_course_specific_questions():
    text = json.dumps(TOPICS).lower()
    for word in ["cs50", "week ", "[cite", "pip install", "pytest"]:
        assert word not in text, word


def test_topics_have_unique_ids_and_enough_questions():
    ids = [t["id"] for t in TOPICS]
    assert len(ids) == len(set(ids))
    assert all(len(t["questions"]) >= 10 for t in TOPICS)


def test_demo_uses_the_same_questions():
    demo = QUESTIONS_FILE.parent.parent / "docs" / "questions.json"
    assert json.loads(demo.read_text(encoding="utf-8")) == json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))


def test_check_answer_multiple_choice():
    q = {"options": ["3", "4"], "answer": "3"}
    assert check_answer("3", q) is True
    assert check_answer("4", q) is False


def test_check_answer_typed():
    q = {"answer": "strip", "accept": ["str.strip"]}
    for given in ["strip", " Strip ", "strip()", ".strip()", "str.strip"]:
        assert check_answer(given, q) is True, given
    assert check_answer("split", q) is False
    assert check_answer(None, q) is False


def test_calculate_score():
    assert calculate_score(3, 3) == (100.0, "Pass")
    assert calculate_score(7, 10) == (70.0, "Pass")
    assert calculate_score(2, 3) == (66.7, "Fail")
    assert calculate_score(0, 0) == (0.0, "Fail")


def test_mixed_questions():
    picked = mixed_questions(TOPICS, 15)
    assert len(picked) == 15
    assert len({json.dumps(q) for q in picked}) == 15


def test_history_round_trip(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHON_REVIEWER_HOME", str(tmp_path))
    save_history("Ana", "Loops", 9, 12, 75.0, "Pass")
    save_history("Ben", "Strings", 5, 12, 41.7, "Fail")
    rows = read_history("ana")
    assert len(rows) == 1
    assert rows[0]["Module"] == "Loops" and rows[0]["Verdict"] == "Pass"
