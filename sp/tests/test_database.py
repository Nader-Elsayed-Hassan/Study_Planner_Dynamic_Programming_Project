"""Run from the project folder:  python -m unittest"""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from core import database as db


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        db.DB_PATH = Path(self.folder.name) / "test.db"      # use a throw-away database
        db.init_db()

    def tearDown(self):
        self.folder.cleanup()

    def add_subject(self, name="Math"):
        return db.execute("INSERT INTO subjects (name, color) VALUES (?, ?)", (name, "#4F46E5"))

    def test_insert_and_query(self):
        subject_id = self.add_subject()
        db.execute("INSERT INTO tasks (title, subject_id, due_date, priority) VALUES (?,?,?,?)",
                   ("Homework", subject_id, "2026-12-20", "High"))
        task = db.query("SELECT * FROM tasks")[0]
        self.assertEqual((task["title"], task["priority"], task["is_done"]), ("Homework", "High", 0))

    def test_subject_names_are_unique(self):
        self.add_subject()
        with self.assertRaises(sqlite3.IntegrityError):
            self.add_subject()

    def test_deleting_subject_deletes_tasks_but_keeps_sessions(self):
        subject_id = self.add_subject()
        db.execute("INSERT INTO tasks (title, subject_id, due_date) VALUES (?,?,?)", ("T", subject_id, "2026-12-20"))
        db.execute("INSERT INTO study_sessions (subject_id, started_at, duration_seconds) VALUES (?,?,?)",
                   (subject_id, "2026-12-14 10:00", 600))
        db.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
        self.assertEqual(db.scalar("SELECT COUNT(*) FROM tasks"), 0)
        self.assertEqual(db.scalar("SELECT COUNT(*) FROM study_sessions"), 1)
        self.assertIsNone(db.query("SELECT subject_id FROM study_sessions")[0][0])

    def test_scalar_sum_of_study_time(self):
        for seconds in (600, 900):
            db.execute("INSERT INTO study_sessions (started_at, duration_seconds) VALUES (?,?)",
                       ("2026-12-14 10:00", seconds))
        self.assertEqual(db.scalar("SELECT SUM(duration_seconds) FROM study_sessions"), 1500)


if __name__ == "__main__":
    unittest.main()
