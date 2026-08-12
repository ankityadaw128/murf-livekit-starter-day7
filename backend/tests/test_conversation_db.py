import json
import os
import tempfile
from pathlib import Path

import pytest

import db


@pytest.fixture
def temp_db_and_json():
    """Provides a temporary SQLite database and JSON file for conversation history tests."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp_db:
        db_path = Path(tmp_db.name)
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp_json:
        json_path = Path(tmp_json.name)

    db.init_db(db_path)
    yield db_path, json_path

    if db_path.exists():
        os.remove(db_path)
    if json_path.exists():
        os.remove(json_path)


def test_save_and_retrieve_conversation_turns(temp_db_and_json):
    """Test saving user and assistant conversation turns into SQLite database and JSON log."""
    db_path, json_path = temp_db_and_json
    session_id = "room_session_101"
    user_id = "user_ramesh"

    # User turn
    turn1 = db.save_conversation_turn(
        session_id=session_id,
        role="user",
        message="Namaste! I need details about PM-Kisan scheme.",
        user_id=user_id,
        db_path=db_path,
        json_path=json_path,
    )
    assert turn1["role"] == "user"
    assert turn1["message"] == "Namaste! I need details about PM-Kisan scheme."

    # Assistant turn
    turn2 = db.save_conversation_turn(
        session_id=session_id,
        role="assistant",
        message="Namaste Ramesh! PM-Kisan provides 6000 rupees yearly support to eligible farmers.",
        user_id=user_id,
        db_path=db_path,
        json_path=json_path,
    )
    assert turn2["role"] == "assistant"

    # Retrieve from DB
    history = db.get_conversation_history(
        session_id=session_id, db_path=db_path, json_path=json_path
    )
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

    # Retrieve from JSON file
    assert json_path.exists()
    with open(json_path, encoding="utf-8") as f:
        json_data = json.load(f)
    assert len(json_data) == 2
    assert json_data[0]["message"] == "Namaste! I need details about PM-Kisan scheme."


def test_conversation_privacy_sanitization(temp_db_and_json):
    """Test that bank account numbers and card IDs in conversation turns are sanitized before storing."""
    db_path, json_path = temp_db_and_json
    session_id = "privacy_session"

    db.save_conversation_turn(
        session_id=session_id,
        role="user",
        message="My bank account number is 987654321012345 and PAN is ABCDE1234F.",
        db_path=db_path,
        json_path=json_path,
    )

    history = db.get_conversation_history(
        session_id=session_id, db_path=db_path, json_path=json_path
    )
    assert len(history) == 1
    assert "987654321012345" not in history[0]["message"]
    assert "[REDACTED_SENSITIVE]" in history[0]["message"]


def test_conversation_deduplication(temp_db_and_json):
    """Test that identical duplicate message turns in the same session are deduplicated."""
    db_path, json_path = temp_db_and_json
    session_id = "dedup_session"

    # First turn
    turn1 = db.save_conversation_turn(
        session_id=session_id,
        role="user",
        message="Hello AI agent",
        db_path=db_path,
        json_path=json_path,
    )
    assert "id" in turn1

    # Immediate duplicate turn
    turn2 = db.save_conversation_turn(
        session_id=session_id,
        role="user",
        message="Hello AI agent",
        db_path=db_path,
        json_path=json_path,
    )
    assert turn2.get("status") == "skipped_duplicate"

    history = db.get_conversation_history(
        session_id=session_id, db_path=db_path, json_path=json_path
    )
    assert len(history) == 1
