import sqlite3
from datetime import datetime, timezone

from job_card import Job, JobCard

DB_PATH = "jobs.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                customer_name TEXT,
                customer_email TEXT,
                customer_phone TEXT,
                card_json TEXT NOT NULL
            )
        """)


def row_to_job(row) -> Job:
    return Job(
        id=row["id"],
        created_at=row["created_at"],
        status=row["status"],
        customer_name=row["customer_name"] or "",
        customer_email=row["customer_email"] or "",
        customer_phone=row["customer_phone"] or "",
        card=JobCard.model_validate_json(row["card_json"]),
    )


def save_job(name: str, email: str, phone: str, card: JobCard) -> Job:
    status = "awaiting_info" if card.missing_info else "new"
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO jobs (created_at, status, customer_name, customer_email, customer_phone, card_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (created_at, status, name, email, phone, card.model_dump_json()),
        )
        job_id = cursor.lastrowid
    return get_job(job_id)


def get_job(job_id: int) -> Job | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    return row_to_job(row) if row else None


def list_jobs() -> list[Job]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return [row_to_job(r) for r in rows]


def update_status(job_id: int, status: str) -> Job | None:
    with connect() as conn:
        conn.execute("UPDATE jobs SET status = ? WHERE id = ?", (status, job_id))
    return get_job(job_id)