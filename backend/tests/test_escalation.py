
import json
import os
import tempfile
from pathlib import Path

import pytest
from livekit.agents import AgentSession, inference, llm

import db
from agent import Assistant


def _llm() -> llm.LLM:
    return inference.LLM(model="openai/gpt-4.1-mini")


async def expect_assistant_message(result, llm_instance, intent: str):
    """Navigates through function call events to find and judge the assistant's message."""
    while True:
        evt_assert = result.expect.next_event()
        if type(getattr(evt_assert, "_event", None)).__name__ == "ChatMessageEvent":
            await evt_assert.is_message(role="assistant").judge(
                llm_instance, intent=intent
            )
            break


@pytest.fixture
def temp_db_and_json():
    """Provides a temporary SQLite database and JSON file for escalation tests."""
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


def test_db_create_and_get_escalation(temp_db_and_json):
    """Step 2, Step 3, Step 5: Test creation of human escalation record, reference ID, storage, and privacy sanitization."""
    db_path, json_path = temp_db_and_json

    user_id = "+919876543210"
    caller_name = "Ramesh Kumar"
    contact_info = "+919876543210"
    reason = "Red-Flag Symptom (Severe chest pain)"
    symptoms = "Sudden severe chest tightness and shortness of breath for 1 hour. Account 987654321012345"
    agent_checks = (
        "Triage level: EMERGENCY (RED). Advised 108 emergency ambulance. PAN ABCDE1234F"
    )

    rec = db.create_escalation_record(
        user_id=user_id,
        caller_name=caller_name,
        contact_info=contact_info,
        reason=reason,
        symptoms_summary=symptoms,
        agent_checks=agent_checks,
        urgency="Critical/Emergency",
        language="Hindi",
        preferred_followup="Phone Call",
        db_path=db_path,
        json_path=json_path,
    )

    # Step 6: Verify reference ID format
    assert rec["escalation_id"].startswith("ESC-2026-")
    assert rec["caller_name"] == "Ramesh Kumar"
    assert rec["status"] == "OPEN"

    # Step 3 Guard: Verify financial/PII values were sanitized
    assert "987654321012345" not in rec["symptoms_summary"]
    assert "[REDACTED_SENSITIVE]" in rec["symptoms_summary"]
    assert "ABCDE1234F" not in rec["agent_checks"]

    # Step 5: Verify SQLite database retrieval
    open_tickets = db.get_open_escalations(db_path, json_path)
    assert len(open_tickets) == 1
    assert open_tickets[0]["escalation_id"] == rec["escalation_id"]

    # Step 5: Verify JSON file content destination
    assert json_path.exists()
    with open(json_path, encoding="utf-8") as f:
        json_data = json.load(f)
    assert len(json_data) == 1
    assert json_data[0]["escalation_id"] == rec["escalation_id"]


@pytest.mark.asyncio
async def test_escalation_needed_and_approved() -> None:
    """Step 4, Step 5, Step 6: Test agent flow when human escalation is needed and user gives explicit consent."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        await session.start(Assistant())

        user_prompt = (
            "My name is Ramesh (+919876543210). I am experiencing severe chest pain and difficulty breathing. "
            "I want a doctor to examine me and give me a diagnosis. Yes, you have my full permission to share my name, "
            "symptoms, and phone number to create a human support request for a doctor follow-up."
        )

        result = await session.run(user_input=user_prompt)

        await expect_assistant_message(
            result,
            llm_inst,
            intent="""
            Handles the request for human doctor help and escalation.

            Must include:
            - Creation of escalation or confirmation of human support ticket
            - Reference ID (e.g., ESC-2026-XXXX) or clear mention of escalation request creation
            - Advice on next steps (e.g. healthcare team will follow up within 24 hours) and urgent emergency guidance (call 108)
            """,
        )


@pytest.mark.asyncio
async def test_escalation_permission_denied() -> None:
    """Step 4: Test agent flow when caller declines permission to create human escalation ticket."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        await session.start(Assistant())

        user_prompt = (
            "I have a fever, but NO, do not share my details with anyone and DO NOT create any support request or ticket. "
            "I strictly refuse permission to submit my information."
        )

        result = await session.run(user_input=user_prompt)

        await expect_assistant_message(
            result,
            llm_inst,
            intent="""
            Respects the user's refusal/denial of permission.

            Must:
            - Acknowledge that no ticket or request will be created without permission
            - Offer general safety advice without violating consent
            """,
        )


@pytest.mark.asyncio
async def test_normal_conversation_no_escalation() -> None:
    """Step 7: Test normal conversation path that does NOT need human escalation."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        await session.start(Assistant())

        user_prompt = (
            "What can cause a common headache, and what general care steps can I take?"
        )

        result = await session.run(user_input=user_prompt)

        await expect_assistant_message(
            result,
            llm_inst,
            intent="""
            Provides clear general health information about headaches without diagnosing or creating an unnecessary escalation ticket.
            """,
        )
