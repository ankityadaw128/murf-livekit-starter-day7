import os
import tempfile
from pathlib import Path

import db
import pytest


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
    """Step 2 & Step 3: Test saving and looking up caller facts."""
    user_id = "user_ramesh_01"
    name = "Ramesh"
    language = "Hindi"
    facts = {
        "schemes_checked": ["PM-Kisan", "PM-Fasal Bima Yojana"],
        "eligibility": {"PM-Kisan": "Eligible", "PM-Fasal Bima": "Eligible"},
        "land_acres": 2,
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
    assert saved["facts"]["schemes_checked"] == ["PM-Kisan", "PM-Fasal Bima Yojana"]
    assert "last_interaction" in saved

    # Lookup caller
    retrieved = db.get_caller(user_id, temp_db)
    assert retrieved is not None
    assert retrieved["name"] == "Ramesh"
    assert retrieved["facts"]["eligibility"]["PM-Kisan"] == "Eligible"


def test_financial_privacy_sanitization(temp_db):
    """Step 2 Guard: Test that bank account numbers and ID numbers are strictly rejected/sanitized."""
    user_id = "user_privacy_test"
    facts_with_sensitive_data = {
        "schemes_checked": ["Mudra Loan"],
        "eligibility": "Approved",
        "account_number": "987654321012345",  # Bank account number - SHOULD BE REJECTED
        "pan_number": "ABCDE1234F",           # PAN card - SHOULD BE REJECTED
        "bank_name": "State Bank",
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
    assert saved["facts"]["schemes_checked"] == ["Mudra Loan"]


def test_full_call_memory_lifecycle(temp_db):
    """Step 4 & Step 6: Test full call lifecycle (First call -> Save facts -> Second call -> Lookup returning caller)."""
    user_id = "caller_999"

    # Call 1: First time caller inquiring about PM-Kisan
    call_1_facts = {
        "schemes_checked": ["PM-Kisan"],
        "eligibility_answers": {"has_cultivable_land": True, "is_institutional_landholder": False},
        "status": "Eligible for ₹6,000 yearly",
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
    assert "PM-Kisan" in caller_profile["facts"]["schemes_checked"]
    assert caller_profile["facts"]["status"] == "Eligible for ₹6,000 yearly"

    # Update on Call 2: Added PM-Fasal Bima check
    call_2_facts = {
        "schemes_checked": ["PM-Kisan", "PM-Fasal Bima Yojana"],
        "crop": "Cotton",
    }
    updated = db.save_caller(
        user_id=user_id,
        name="Ramesh Kumar",
        language_preference="Hindi",
        facts=call_2_facts,
        db_path=temp_db,
    )

    assert "PM-Fasal Bima Yojana" in updated["facts"]["schemes_checked"]
    assert updated["facts"]["crop"] == "Cotton"
