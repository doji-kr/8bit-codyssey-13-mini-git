"""Run the mission SQL and demonstrate the constraints against fixture data."""

import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify():
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript((HERE / "schema.sql").read_text())
        conn.executescript((HERE / "sample_data.sql").read_text())
        assert conn.execute("PRAGMA foreign_keys").fetchone() == (1,)
        for name, expected in (("games", 10), ("users", 10), ("chat_sessions", 10), ("chat_messages", 12)):
            count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            assert count == expected
            print(f"{name}: {count}")

        sql = (HERE / "queries.sql").read_text()
        statements = [item for item in sql.split(";") if sqlite3.complete_statement(item + ";") and item.strip()]
        expected_counts = [3, 3, 10, 4, 13, 7, 6, 2, 1, 1]
        assert len(statements) == len(expected_counts)
        for number, (statement, count) in enumerate(zip(statements, expected_counts), 1):
            rows = conn.execute(statement).fetchall()
            assert len(rows) == count, (number, rows)
            print(f"query {number:02}: {rows}")

        invalid = (
            ("기본 키", "INSERT INTO games VALUES (1,'duplicate-id','New','Manual')", "games.id"),
            ("외래 키", "INSERT INTO chat_sessions (user_id, game_id) VALUES (99,1)", "FOREIGN KEY"),
            ("NOT NULL", "INSERT INTO games (slug,title,guide_text) VALUES ('blank',NULL,'Manual')", "games.title"),
            ("UNIQUE", "INSERT INTO games (slug,title,guide_text) VALUES ('dotch-1','Dup','Manual')", "games.slug"),
        )
        for label, statement, expected in invalid:
            try:
                conn.execute(statement)
            except sqlite3.IntegrityError as error:
                assert expected in str(error)
                print(f"{label}: {error}")
            else:
                raise AssertionError(f"Constraint accepted: {label}")

        conn.executescript("""
            CREATE TEMP TABLE combined (session_id INTEGER, slug TEXT, title TEXT);
            INSERT INTO combined
            SELECT s.id, g.slug, g.title FROM chat_sessions s
            JOIN games g ON g.id = s.game_id WHERE g.slug = 'dotch-1';
            UPDATE combined SET title = 'Dotch-1 Revised' WHERE session_id = 1;
            UPDATE games SET title = 'Dotch-1 Revised' WHERE slug = 'dotch-1';
        """)
        before = conn.execute("SELECT DISTINCT title FROM combined ORDER BY title").fetchall()
        after = conn.execute("""
            SELECT DISTINCT g.title FROM chat_sessions s JOIN games g ON g.id = s.game_id
            WHERE g.slug = 'dotch-1'
        """).fetchall()
        assert before == [("Dotch-1",), ("Dotch-1 Revised",)]
        assert after == [("Dotch-1 Revised",)]
        print(f"중복 테이블: {before}")
        print(f"정규화 후: {after}")
    finally:
        conn.close()


if __name__ == "__main__":
    verify()
