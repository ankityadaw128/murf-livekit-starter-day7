import json
import logging
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger("caller_db")

DB_FILE = Path(__file__).parent.parent / "caller_memory.db"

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


def sanitize_facts(facts: Dict[str, Any]) -> Dict[str, Any]:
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
        if any(re.search(pat, val_str, re.IGNORECASE) for pat in SENSITIVE_VALUE_PATTERNS):
            logger.warning(f"Rejected sensitive value for key '{key}' from caller facts.")
            continue

        if isinstance(value, dict):
            sanitized[key] = sanitize_facts(value)
        else:
            sanitized[key] = value

    return sanitized


def init_db(db_path: Path = DB_FILE) -> None:
    """Initializes SQLite caller database and creates callers table if it does not exist."""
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
        conn.commit()
    logger.info(f"Database initialized at {db_path}")


def get_caller(user_id: str, db_path: Path = DB_FILE) -> Optional[Dict[str, Any]]:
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
    facts: Optional[Dict[str, Any]] = None,
    db_path: Path = DB_FILE,
) -> Dict[str, Any]:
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
                (user_id, name, language_preference, json.dumps(merged_facts), now_iso, created_at),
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
) -> Dict[str, Any]:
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

