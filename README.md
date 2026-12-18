# Python Reviewer

[![PyPI](https://img.shields.io/pypi/v/cs50p-python-reviewer-ian)](https://pypi.org/project/cs50p-python-reviewer-ian/) [![Python](https://img.shields.io/pypi/pyversions/cs50p-python-reviewer-ian)](https://pypi.org/project/cs50p-python-reviewer-ian/) [![tests](https://github.com/iancarlogv21/cs50p-python-reviewer/actions/workflows/tests.yml/badge.svg)](https://github.com/iancarlogv21/cs50p-python-reviewer/actions/workflows/tests.yml)

**[Try it in your browser →](https://iancarlogv21.github.io/cs50p-python-reviewer/)**

A free reviewer for anyone learning Python. Practice one topic at a time with 144 questions, from strings and loops to classes and regular expressions. Read real code, pick the answer, and see why right away.

It started as my final project for CS50's Introduction to Programming with Python, and now covers Python itself, for any course or for learning on your own.

## Install

```sh
pip install cs50p-python-reviewer-ian
python-review
```

It needs Python 3.8 or newer. `cs50p-review` still works too.

## What it covers

| Topic | Questions |
| --- | --- |
| Variables, types and math | 12 |
| Strings | 12 |
| Conditions and booleans | 12 |
| Loops | 12 |
| Lists and tuples | 12 |
| Dictionaries and sets | 12 |
| Functions | 12 |
| Errors and exceptions | 12 |
| Files | 12 |
| Comprehensions and generators | 12 |
| Classes and objects | 12 |
| Regular expressions | 12 |

Most questions show a short piece of code and ask what it prints or what error it raises. The tests run every one of those snippets with real Python, so the answers can't drift from what Python actually does.

## How it works

- **Practice a topic**, or take a **mixed quiz** of 15 random questions.
- Multiple-choice answers come in a new order each time, so you learn the answer, not the letter.
- Typed answers accept small differences: `strip`, `strip()` and `.strip()` all count.
- Every answer shows a short explanation, right or wrong.
- At the end you can **try the ones you missed** again.
- Scores are saved on your computer in `~/.python-reviewer/history.csv`, under your name.

## Run it from the source

```sh
git clone https://github.com/iancarlogv21/cs50p-python-reviewer
cd cs50p-python-reviewer
pip install rich pytest
python project.py
pytest
```

## Add a question

Questions live in [`cs50p_reviewer/questions.json`](cs50p_reviewer/questions.json), grouped by topic:

```json
{
  "question": "What does this print?",
  "code": "print(7 // 2)",
  "options": ["3.5", "3", "4", "3.0"],
  "answer": "3",
  "explanation": "// is floor division: it divides and drops the part after the decimal point."
}
```

Leave out `options` for a typed answer, and list other accepted spellings in `accept`. Copy the file to `docs/questions.json` too, so the browser version stays the same; the tests check that both match.

## License

MIT
