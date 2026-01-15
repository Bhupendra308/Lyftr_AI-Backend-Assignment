import sqlite3
from datetime import datetime

def get_conn(db_path: str):
    return sqlite3.connect(db_path, check_same_thread=False)

def insert_message(conn, msg: dict):
    try:
        conn.execute(
            """
            INSERT INTO messages
            (message_id, from_msisdn, to_msisdn, ts, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                msg["message_id"],
                msg["from"],
                msg["to"],
                msg["ts"],
                msg.get("text"),
                datetime.utcnow().isoformat() + "Z",
            )
        )
        conn.commit()
        return "created", False
    except sqlite3.IntegrityError:
        return "duplicate", True

def list_messages(conn, filters, limit, offset):
    where = []
    args = []

    if filters.get("from"):
        where.append("from_msisdn = ?")
        args.append(filters["from"])

    if filters.get("since"):
        where.append("ts >= ?")
        args.append(filters["since"])

    if filters.get("q"):
        where.append("LOWER(text) LIKE ?")
        args.append(f"%{filters['q'].lower()}%")

    where_sql = "WHERE " + " AND ".join(where) if where else ""

    total = conn.execute(
        f"SELECT COUNT(*) FROM messages {where_sql}", args
    ).fetchone()[0]

    rows = conn.execute(
        f"""
        SELECT message_id, from_msisdn, to_msisdn, ts, text
        FROM messages
        {where_sql}
        ORDER BY ts ASC, message_id ASC
        LIMIT ? OFFSET ?
        """,
        args + [limit, offset]
    ).fetchall()

    data = [
        {
            "message_id": r[0],
            "from": r[1],
            "to": r[2],
            "ts": r[3],
            "text": r[4],
        }
        for r in rows
    ]

    return data, total
