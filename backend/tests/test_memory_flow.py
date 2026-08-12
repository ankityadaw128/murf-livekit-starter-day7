import os
import tempfile
from pathlib import Path

import pytest

import db


@pytest.fixture
def temp_db():
    """Provides a temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = Path(tmp.name)

    db.init_db(db_path)
    yield db_path

    if db_path.exists():
        os.remove(db_path)


def test_db_initialization(temp_db):
    """Step 1: Test that SQLite database is initialized and table is created."""
    assert temp_db.exists()
    record = db.get_caller("non_existent_user", temp_db)
    assert record is None


def test_save_and_lookup_caller(temp_db):
    """Step 2 & Step 3: Test saving and looking up caller health facts."""
    user_id = "user_ramesh_01"
    name = "Ramesh"
    language = "Hindi"
    facts = {
        "health_checks": ["Symptom Triage", "PHC Wagholi Lookup"],
        "triage_result": {"fever_duration": "2 days", "triage_level": "ROUTINE"},
        "nearest_phc": "PHC Wagholi",
    }

    # Save caller details
    saved = db.save_caller(
        user_id=user_id,
        name=name,
        language_preference=language,
        facts=facts,
        db_path=temp_db,
    )

    assert saved["user_id"] == user_id
    assert saved["name"] == name
    assert saved["language_preference"] == language
    assert saved["facts"]["health_checks"] == ["Symptom Triage", "PHC Wagholi Lookup"]
    assert "last_interaction" in saved

    # Lookup caller
    retrieved = db.get_caller(user_id, temp_db)
    assert retrieved is not None
    assert retrieved["name"] == "Ramesh"
    assert retrieved["facts"]["triage_result"]["triage_level"] == "ROUTINE"


def test_financial_privacy_sanitization(temp_db):
    """Step 2 Guard: Test that bank account numbers and ID numbers are strictly rejected/sanitized."""
    user_id = "user_privacy_test"
    facts_with_sensitive_data = {
        "health_checks": ["Symptom Triage"],
        "triage_level": "URGENT",
        "account_number": "987654321012345",  # Bank account number - SHOULD BE REJECTED
        "pan_number": "ABCDE1234F",  # PAN card - SHOULD BE REJECTED
        "facility_name": "PHC Wagholi",
    }

    saved = db.save_caller(
        user_id=user_id,
        name="Sita",
        language_preference="English",
        facts=facts_with_sensitive_data,
        db_path=temp_db,
    )

    # Verify sensitive fields were stripped
    assert "account_number" not in saved["facts"]
    assert "pan_number" not in saved["facts"]
    assert saved["facts"]["health_checks"] == ["Symptom Triage"]


def test_full_call_memory_lifecycle(temp_db):
    """Step 4 & Step 6: Test full call lifecycle (First call -> Save facts -> Second call -> Lookup returning caller)."""
    user_id = "caller_999"

    # Call 1: First time caller inquiring about symptoms and PHC
    call_1_facts = {
        "health_checks": ["Symptom Triage"],
        "triage_answers": {
            "has_chest_pain": False,
            "has_fever": True,
        },
        "status": "Routine rest advised, visit PHC Wagholi if fever persists",
    }
    db.save_caller(
        user_id=user_id,
        name="Ramesh Kumar",
        language_preference="Hindi",
        facts=call_1_facts,
        db_path=temp_db,
    )

    # Call 2: Caller rings back later
    caller_profile = db.get_caller(user_id, temp_db)
    assert caller_profile["name"] == "Ramesh Kumar"
    assert "Symptom Triage" in caller_profile["facts"]["health_checks"]
    assert "Routine rest" in caller_profile["facts"]["status"]

    # Update on Call 2: Added PHC facility visit check
    call_2_facts = {
        "health_checks": ["Symptom Triage", "PHC Facility Visit"],
        "facility": "PHC Wagholi",
    }
    updated = db.save_caller(
        user_id=user_id,
        name="Ramesh Kumar",
        language_preference="Hindi",
        facts=call_2_facts,
        db_path=temp_db,
    )

    assert "PHC Facility Visit" in updated["facts"]["health_checks"]
    assert updated["facts"]["facility"] == "PHC Wagholi"
