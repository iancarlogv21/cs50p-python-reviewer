import csv
import json
import os
import random
import sys
from datetime import datetime
from pathlib import Path

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

console = Console()

QUESTIONS_FILE = Path(__file__).with_name("questions.json")
LETTERS = "ABCD"
PASSING = 70.0
MIXED_SIZE = 15
HISTORY_HEADER = ["Timestamp", "User", "Module", "Score", "Total", "Percentage", "Verdict"]


def main():
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[cyan]Bye![/cyan]")


def menu():
    console.clear()
    console.print(
        Panel(
            Text.assemble(
                ("Python Reviewer\n", "bold"),
                ("Practice Python one topic at a time, right in your terminal.", "dim"),
            ),
            box=box.ROUNDED,
            padding=(1, 3),
            border_style="cyan",
        )
    )
    name = Prompt.ask("Your name").strip().title() or "Guest"
    topics = load_topics()

    while True:
        console.clear()
        options = Table(box=None, show_header=False, padding=(0, 2))
        options.add_column(style="bold cyan", justify="right")
        options.add_column()
        options.add_row("1", "Practice a topic")
        options.add_row("2", f"Mixed quiz ({MIXED_SIZE} random questions)")
        options.add_row("3", "Your scores")
        options.add_row("4", "Quit")
        console.print(Panel(options, title=f"Hi, {name}", title_align="left", border_style="cyan", box=box.ROUNDED))
        choice = Prompt.ask("Pick one", choices=["1", "2", "3", "4"], show_choices=False)

        if choice == "1":
            topic = pick_topic(topics)
            if topic:
                run_quiz(name, topic["name"], list(topic["questions"]))
        elif choice == "2":
            run_quiz(name, "Mixed quiz", mixed_questions(topics, MIXED_SIZE))
        elif choice == "3":
            show_history(name)
        else:
            console.print("[bold cyan]Keep practicing. See you next time![/bold cyan]")
            sys.exit(0)


def pick_topic(topics):
    console.clear()
    table = Table(title="Topics", box=box.SIMPLE_HEAD, title_justify="left")
    table.add_column("#", style="bold cyan", justify="right")
    table.add_column("Topic")
    table.add_column("Questions", justify="right", style="dim")
    for i, topic in enumerate(topics, start=1):
        table.add_row(str(i), topic["name"], str(len(topic["questions"])))
    table.add_row("0", "[dim]Back[/dim]", "")
    console.print(table)
    choice = Prompt.ask("Topic number", choices=[str(i) for i in range(len(topics) + 1)], show_choices=False)
    return None if choice == "0" else topics[int(choice) - 1]


def run_quiz(name, title, questions):
    random.shuffle(questions)
    total = len(questions)
    score = 0
    missed = []
    console.clear()
    console.print(Panel(f"{title}: {total} questions", border_style="cyan", box=box.ROUNDED))

    for number, q in enumerate(questions, start=1):
        if ask(q, f"{number}/{total}"):
            score += 1
        else:
            missed.append(q)

    percentage, verdict = calculate_score(score, total)
    save_history(name, title, score, total, percentage, verdict)
    color = "green" if verdict == "Pass" else "red"
    console.print()
    console.print(
        Panel(
            Text.assemble((f"{score}/{total}", f"bold {color}"), f"  ({percentage}%)  ", (verdict, f"bold {color}")),
            title="Result",
            title_align="left",
            border_style=color,
            box=box.ROUNDED,
        )
    )

    if missed and Prompt.ask("Try the ones you missed again?", choices=["y", "n"], default="y") == "y":
        fixed = sum(ask(q, "Second try") for q in missed)
        console.print(f"\n[bold]You got {fixed} of {len(missed)} right on the second try.[/bold]")

    Prompt.ask("\nPress Enter for the menu", default="", show_default=False)


def ask(q, label):
    """Show one question, read the answer and give feedback. Returns True when it is right."""
    parts = [Text(q["question"], style="bold")]
    if q.get("code"):
        parts.append(Text())
        parts.append(Syntax(q["code"], "python", theme="monokai", background_color="default"))
    options = None
    if q.get("options"):
        options = random.sample(q["options"], len(q["options"]))
        parts.append(Text())
        for i, text in enumerate(options):
            parts.append(Text.assemble((f"  {LETTERS[i]}  ", "bold cyan"), text))
    console.print()
    console.print(Panel(Group(*parts), title=label, title_align="left", border_style="blue", box=box.ROUNDED, padding=(1, 2)))

    if options:
        letters = LETTERS[: len(options)]
        letter = Prompt.ask("Your answer", choices=list(letters) + list(letters.lower()), show_choices=False)
        given = options[letters.index(letter.upper())]
    else:
        given = Prompt.ask("Your answer")

    correct = check_answer(given, q)
    if correct:
        console.print("[bold green]✔ Correct[/bold green]")
    else:
        console.print(Text.assemble(("✖ Not quite. ", "bold red"), "The answer is ", (q["answer"], "bold")))
    console.print(Text(q["explanation"], style="dim"))
    return correct


def load_topics(path=QUESTIONS_FILE):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    topics = data.get("topics") if isinstance(data, dict) else None
    if not topics:
        raise ValueError("No topics found in the question file")
    return topics


def mixed_questions(topics, size):
    pool = [q for topic in topics for q in topic["questions"]]
    return random.sample(pool, min(size, len(pool)))


def normalize(answer):
    text = str(answer).strip().lower()
    if text.endswith("()"):
        text = text[:-2]
    return text.lstrip(".@").strip()


def check_answer(given, question):
    if not isinstance(given, str):
        return False
    if question.get("options"):
        return given.strip() == question["answer"]
    accepted = [question["answer"], *question.get("accept", [])]
    return normalize(given) in {normalize(a) for a in accepted}


def calculate_score(correct, total):
    if total <= 0:
        return 0.0, "Fail"
    percentage = round(correct / total * 100, 1)
    return percentage, "Pass" if percentage >= PASSING else "Fail"


def history_file():
    home = os.environ.get("PYTHON_REVIEWER_HOME")
    folder = Path(home) if home else Path.home() / ".python-reviewer"
    return folder / "history.csv"


def save_history(name, title, score, total, percentage, verdict):
    path = history_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new:
            writer.writerow(HISTORY_HEADER)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), name, title, score, total, percentage, verdict])


def read_history(name):
    path = history_file()
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    return [r for r in rows if (r.get("User") or "").strip().lower() == name.strip().lower()]


def show_history(name):
    console.clear()
    rows = read_history(name)
    if not rows:
        console.print(f"[yellow]No scores yet for {name}. Finish a quiz first.[/yellow]")
    else:
        table = Table(title=f"Scores for {name}", box=box.SIMPLE_HEAD, title_justify="left")
        table.add_column("When", style="dim")
        table.add_column("Topic")
        table.add_column("Score", justify="right")
        table.add_column("")
        for r in rows[-15:]:
            color = "green" if r["Verdict"] == "Pass" else "red"
            table.add_row(r["Timestamp"], r["Module"], f"{r['Score']}/{r['Total']} ({r['Percentage']}%)", f"[{color}]{r['Verdict']}[/{color}]")
        console.print(table)
        console.print(f"[dim]Saved in {history_file()}[/dim]")
    Prompt.ask("\nPress Enter for the menu", default="", show_default=False)


if __name__ == "__main__":
    main()
