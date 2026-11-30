import io
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from docx import Document

ROOT = Path(__file__).resolve().parent


def connect():
    """Відкрити базу та підготувати таблиці для анкет і відгуків."""
    db = sqlite3.connect(ROOT / "lab.sqlite", timeout=15)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
          id INTEGER PRIMARY KEY, name TEXT, age INTEGER, major TEXT,
          gpa REAL, dorm INTEGER, timestamp TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS feedback (
          id INTEGER PRIMARY KEY, name TEXT, comment TEXT, rating INTEGER,
          topics TEXT, filename TEXT, attachment BLOB);
    """)
    return db


def save(table, values):
    """Додати запис і оновити CSV з усіх рядків під блокуванням запису."""
    queries = {
        "students": "INSERT INTO students(name,age,major,gpa,dorm) VALUES(?,?,?,?,?)",
        "feedback": "INSERT INTO feedback(name,comment,rating,topics,filename,attachment) VALUES(?,?,?,?,?,?)",
    }
    with closing(connect()) as db, db:
        db.execute(queries[table], values)
        path = ROOT / f"{table}.csv"
        # Перезапис знімка дає один заголовок і для нового, і для наявного CSV.
        columns = "*" if table == "students" else "id,name,comment,rating,topics,filename"
        frame = pd.read_sql_query(f"SELECT {columns} FROM {table} ORDER BY id", db)
        temp = path.with_suffix(".tmp")
        frame.to_csv(temp, index=False, encoding="utf-8-sig", header=True)
        if path.exists():
            temp.replace(path)
        else:
            temp.rename(path)


def document(name, position, date, reason):
    """Сформувати заяву у форматі DOCX у пам’яті."""
    doc = Document()
    doc.add_heading("Заява", 0)
    doc.add_paragraph(f"Від: {name}, {position}")
    doc.add_paragraph(reason)
    doc.add_paragraph(date.strftime("%d.%m.%Y"))
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
