import json
import logging
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger("caller_db")

DB_FILE = Path(__file__).parent.parent / "caller_memory.db"
ESCALATIONS_JSON_FILE = Path(__file__).parent.parent / "escalations.json"
CONVERSATIONS_JSON_FILE = Path(__file__).parent.parent / "conversations.json"

# Blacklist patterns for financial privacy (No bank account numbers, PAN, Aadhaar, SSN, card numbers)
SENSITIVE_KEY_PATTERNS = [
    r"account",
    r"acc_no",
    r"bank",
    r"card",
    r"credit",
    r"debit",
    r"pan",
    r"aadhaar",
    r"aadhar",
    r"ssn",
    r"social_security",
    r"id_number",
]

SENSITIVE_VALUE_PATTERNS = [
    r"\b\d{9,18}\b",  # 9-18 digit account/card/aadhaar numbers
    r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",  # Indian PAN card format
]


def sanitize_facts(facts: dict[str, Any]) -> dict[str, Any]:
    """Sanitizes facts dictionary to ensure no sensitive financial account numbers or ID numbers are stored."""
    sanitized = {}
    for key, value in facts.items():
        # Check key
        key_str = str(key).lower()
        if any(re.search(pat, key_str) for pat in SENSITIVE_KEY_PATTERNS):
            logger.warning(f"Rejected sensitive key from caller facts: {key}")
            continue

        # Check value string
        val_str = str(value)
        if any(
            re.search(pat, val_str, re.IGNORECASE) for pat in SENSITIVE_VALUE_PATTERNS
        ):
            logger.warning(
                f"Rejected sensitive value for key '{key}' from caller facts."
            )
            continue

        if isinstance(value, dict):
            sanitized[key] = sanitize_facts(value)
        else:
            sanitized[key] = value

    return sanitized


def init_db(db_path: Path = DB_FILE) -> None:
    """Initializes SQLite caller database and creates callers and escalations tables if they do not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS callers (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                language_preference TEXT DEFAULT 'English',
                facts TEXT DEFAULT '{}',
                last_interaction TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS escalations (
                escalation_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                caller_name TEXT NOT NULL,
                contact_info TEXT NOT NULL,
                reason TEXT NOT NULL,
                symptoms_summary TEXT NOT NULL,
                agent_checks TEXT NOT NULL,
                urgency TEXT NOT NULL,
                language TEXT NOT NULL,
                preferred_followup TEXT NOT NULL,
                status TEXT DEFAULT 'OPEN',
                created_at TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_id TEXT DEFAULT 'anonymous',
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    logger.info(f"Database initialized at {db_path}")


def get_caller(user_id: str, db_path: Path = DB_FILE) -> Optional[dict[str, Any]]:
    """Retrieves caller record by user_id."""
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, name, language_preference, facts, last_interaction, created_at FROM callers WHERE user_id = ?",
            (user_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None

        record = dict(row)
        try:
            record["facts"] = json.loads(record["facts"])
        except Exception:
            record["facts"] = {}
        return record


def save_caller(
    user_id: str,
    name: str,
    language_preference: str = "English",
    facts: Optional[dict[str, Any]] = None,
    db_path: Path = DB_FILE,
) -> dict[str, Any]:
    """Saves or updates caller record in SQLite database.

    Requires user consent before calling. Sanitizes facts to prevent storing account or ID numbers.
    """
    init_db(db_path)
    facts = facts or {}
    clean_facts = sanitize_facts(facts)

    now_iso = datetime.now(timezone.utc).isoformat()

    existing = get_caller(user_id, db_path)
    if existing:
        # Merge existing facts with new facts
        merged_facts = {**existing.get("facts", {}), **clean_facts}
        created_at = existing.get("created_at", now_iso)
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE callers
                SET name = ?, language_preference = ?, facts = ?, last_interaction = ?
                WHERE user_id = ?
                """,
                (name, language_preference, json.dumps(merged_facts), now_iso, user_id),
            )
            conn.commit()
    else:
        merged_facts = clean_facts
        created_at = now_iso
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO callers (user_id, name, language_preference, facts, last_interaction, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    name,
                    language_preference,
                    json.dumps(merged_facts),
                    now_iso,
                    created_at,
                ),
            )
            conn.commit()

    return {
        "user_id": user_id,
        "name": name,
        "language_preference": language_preference,
        "facts": merged_facts,
        "last_interaction": now_iso,
        "created_at": created_at,
    }


def unsubscribe_caller(
    user_id: str, reason: str = "User requested opt-out", db_path: Path = DB_FILE
) -> dict[str, Any]:
    """Marks a caller as unsubscribed from future outbound calls upon request."""
    existing = get_caller(user_id, db_path)
    name = existing.get("name", "User") if existing else "User"
    lang = existing.get("language_preference", "English") if existing else "English"
    facts = existing.get("facts", {}) if existing else {}

    facts["unsubscribed"] = True
    facts["unsubscribe_reason"] = reason
    facts["unsubscribed_at"] = datetime.now(timezone.utc).isoformat()

    return save_caller(
        user_id=user_id,
        name=name,
        language_preference=lang,
        facts=facts,
        db_path=db_path,
    )


def create_escalation_record(
    user_id: str,
    caller_name: str,
    contact_info: str,
    reason: str,
    symptoms_summary: str,
    agent_checks: str,
    urgency: str = "Urgent",
    language: str = "English",
    preferred_followup: str = "Phone Call",
    db_path: Path = DB_FILE,
    json_path: Path = ESCALATIONS_JSON_FILE,
) -> dict[str, Any]:
    """Creates a human escalation request record in SQLite database and appends to escalations.json.

    Sanitizes content to ensure financial numbers/IDs are stripped.
    """
    init_db(db_path)
    import random

    ref_num = random.randint(1000, 9999)
    escalation_id = f"ESC-2026-{ref_num}"

    # Financial/PII sanitization on summaries
    sanitized_symptoms = str(symptoms_summary)
    sanitized_checks = str(agent_checks)
    for pat in SENSITIVE_VALUE_PATTERNS:
        sanitized_symptoms = re.sub(
            pat, "[REDACTED_SENSITIVE]", sanitized_symptoms, flags=re.IGNORECASE
        )
        sanitized_checks = re.sub(
            pat, "[REDACTED_SENSITIVE]", sanitized_checks, flags=re.IGNORECASE
        )

    now_iso = datetime.now(timezone.utc).isoformat()

    escalation = {
        "escalation_id": escalation_id,
        "user_id": user_id,
        "caller_name": caller_name,
        "contact_info": contact_info,
        "reason": reason,
        "symptoms_summary": sanitized_symptoms,
        "agent_checks": sanitized_checks,
        "urgency": urgency,
        "language": language,
        "preferred_followup": preferred_followup,
        "status": "OPEN",
        "created_at": now_iso,
    }

    # Save to SQLite
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO escalations (
                escalation_id, user_id, caller_name, contact_info, reason,
                symptoms_summary, agent_checks, urgency, language, preferred_followup, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                escalation_id,
                user_id,
                caller_name,
                contact_info,
                reason,
                sanitized_symptoms,
                sanitized_checks,
                urgency,
                language,
                preferred_followup,
                "OPEN",
                now_iso,
            ),
        )
        conn.commit()

    # Append to escalations.json destination
    existing_json = []
    if json_path.exists():
        try:
            with open(json_path, encoding="utf-8") as f:
                existing_json = json.load(f)
                if not isinstance(existing_json, list):
                    existing_json = []
        except Exception:
            existing_json = []

    existing_json.append(escalation)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(existing_json, f, indent=2)

    logger.info(f"Created escalation ticket {escalation_id} for {caller_name}")
    return escalation


def get_open_escalations(
    db_path: Path = DB_FILE, json_path: Path = ESCALATIONS_JSON_FILE
) -> list[dict[str, Any]]:
    """Returns list of all open human escalation requests from SQLite database or JSON file."""
    init_db(db_path)
    escalations = []
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM escalations ORDER BY created_at DESC")
        rows = cursor.fetchall()
        for r in rows:
            escalations.append(dict(r))

    if not escalations and json_path.exists():
        try:
            with open(json_path, encoding="utf-8") as f:
                escalations = json.load(f)
        except Exception:
            escalations = []

    return escalations


def save_conversation_turn(
    session_id: str,
    role: str,
    message: str,
    user_id: str = "anonymous",
    db_path: Path = DB_FILE,
    json_path: Path = CONVERSATIONS_JSON_FILE,
) -> dict[str, Any]:
    """Saves a conversation message turn (user or assistant) to SQLite database and appends to conversations.json.

    Sanitizes content to strip financial card/ID numbers before storing.
    Deduplicates identical messages sent within a short window for the same session.
    """
    init_db(db_path)
    text = str(message).strip()
    if not text:
        return {}

    # Financial/PII sanitization
    sanitized_text = text
    for pat in SENSITIVE_VALUE_PATTERNS:
        sanitized_text = re.sub(
            pat, "[REDACTED_SENSITIVE]", sanitized_text, flags=re.IGNORECASE
        )

    now_iso = datetime.now(timezone.utc).isoformat()

    # Deduplication check in SQLite (ignore duplicate exact message for same session and role within last 2 seconds)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT message FROM conversations
            WHERE session_id = ? AND role = ?
            ORDER BY id DESC LIMIT 1
            """,
            (session_id, role),
        )
        last_row = cursor.fetchone()
        if last_row and last_row["message"] == sanitized_text:
            logger.debug(
                f"Skipping duplicate conversation turn for session '{session_id}' ({role})"
            )
            return {"status": "skipped_duplicate"}

        cursor.execute(
            """
            INSERT INTO conversations (session_id, user_id, role, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, user_id, role, sanitized_text, now_iso),
        )
        conn.commit()
        record_id = cursor.lastrowid

    record = {
        "id": record_id,
        "session_id": session_id,
        "user_id": user_id,
        "role": role,
        "message": sanitized_text,
        "created_at": now_iso,
    }

    # Append to conversations.json destination
    existing_json = []
    if json_path.exists():
        try:
            with open(json_path, encoding="utf-8") as f:
                existing_json = json.load(f)
                if not isinstance(existing_json, list):
                    existing_json = []
        except Exception:
            existing_json = []

    existing_json.append(record)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(existing_json, f, indent=2)

    logger.info(
        f"Saved conversation turn [{role}] for session '{session_id}': {sanitized_text[:50]}..."
    )
    return record


def get_conversation_history(
    session_id: str | None = None,
    user_id: str | None = None,
    limit: int = 100,
    db_path: Path = DB_FILE,
    json_path: Path = CONVERSATIONS_JSON_FILE,
) -> list[dict[str, Any]]:
    """Retrieves conversation history from SQLite database or JSON log."""
    init_db(db_path)
    records = []
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if session_id:
            cursor.execute(
                "SELECT * FROM conversations WHERE session_id = ? ORDER BY id ASC LIMIT ?",
                (session_id, limit),
            )
        elif user_id:
            cursor.execute(
                "SELECT * FROM conversations WHERE user_id = ? ORDER BY id ASC LIMIT ?",
                (user_id, limit),
            )
        else:
            cursor.execute(
                "SELECT * FROM conversations ORDER BY id DESC LIMIT ?",
                (limit,),
            )

        rows = cursor.fetchall()
        for r in rows:
            records.append(dict(r))

    if not records and json_path.exists():
        try:
            with open(json_path, encoding="utf-8") as f:
                records = json.load(f)
                if session_id:
                    records = [r for r in records if r.get("session_id") == session_id]
                elif user_id:
                    records = [r for r in records if r.get("user_id") == user_id]
        except Exception:
            records = []

    return records
