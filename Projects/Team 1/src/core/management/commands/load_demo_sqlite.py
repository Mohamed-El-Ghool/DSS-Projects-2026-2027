
"""Demo mode WITHOUT SQL Server: converts the SQL Server database to SQLite."""
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection

SQL_FILES = [
    "FTIDSS_Full_Database_With_Data.sql",
    "02_Add_Upcoming_Matches.sql",
]


def load(conn=None, include_upcoming=False):
    conn = conn or connection

    # Database folder is outside src, in the project root.
    base = Path(settings.BASE_DIR).parent / "database"

    sql_file = base / SQL_FILES[0]

    if not sql_file.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file}")

    text = sql_file.read_text(encoding="utf-8")

    text = re.sub(
        r"(?im)^\s*(GO|USE\s+\w+;|CREATE DATABASE\s+\w+;)\s*$",
        "",
        text,
    )
    text = re.sub(r"(?m)^\s*--.*$", "", text)
    text = re.sub(r"\bN'", "'", text)
    text = re.sub(
        r"INT FOREIGN KEY REFERENCES \w+\(\w+\)",
        "INT",
        text,
    )

    with conn.cursor() as cur:
        statements = [
            s.strip()
            for s in re.split(r";[ \t]*\r?\n", text + "\n")
            if s.strip().rstrip(";")
        ]

        for stmt in statements:
            cur.execute(stmt.rstrip(";"))

        if include_upcoming:
            rows = [
                (14, "Ismaily SC", "2027-01-09", "January", "League Matchday 1", "Balanced", "Home"),
                (15, "Smouha SC", "2027-01-16", "January", "League Matchday 2", "Low Block", "Away"),
                (16, "ENPPI", "2027-01-23", "January", "League Matchday 3", "Unknown", "Home"),
                (17, "Ceramica Cleopatra", "2027-02-06", "February", "League Matchday 4", "High Press", "Away"),
                (18, "Future FC", "2027-02-13", "February", "League Matchday 5", "Balanced", "Home"),
                (19, "Al Masry", "2027-02-20", "February", "League Matchday 6", "Unknown", "Away"),
            ]

            for r in rows:
                cur.execute(
                    "INSERT INTO Matches "
                    "(MatchID, OpponentName, MatchDate, MonthName, TournamentStage, "
                    "OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,'Scheduled',0,0)",
                    list(r),
                )


class Command(BaseCommand):
    help = "SQLite demo mode: create FTIDSS tables and load sample data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--upcoming",
            action="store_true",
            help="Also add the 6 upcoming matches (14-19)",
        )

    def handle(self, *args, **opts):
        if connection.vendor != "sqlite":
            self.stderr.write(
                "This command is only for SQLite demo mode."
            )
            return

        load(include_upcoming=opts["upcoming"])
        self.stdout.write(
            self.style.SUCCESS("Demo tables created and loaded.")
        )
