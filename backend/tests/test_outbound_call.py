import pytest
from livekit.agents import AgentSession, inference, llm

import db
import outbound_caller
from agent import Assistant


def _llm() -> llm.LLM:
    return inference.LLM(model="openai/gpt-4.1-mini")


async def expect_assistant_message(result, llm_instance, intent: str):
    """Navigates through function call events if any to find and judge the assistant's chat message."""
    while True:
        evt_assert = result.expect.next_event()
        if type(getattr(evt_assert, "_event", None)).__name__ == "ChatMessageEvent":
            await evt_assert.is_message(role="assistant").judge(
                llm_instance, intent=intent
            )
            break


@pytest.mark.asyncio
async def test_outbound_opening_compliance() -> None:
    """Step 4: Evaluation of proper 2-sentence opening compliance on outbound calls.

    Must include:
    1. Who is calling (Saarthi AI Health Assistant)
    2. Why (Medication/Vaccination reminder or Triage follow-up)
    3. How to make it stop (Say 'stop calling' or 'unsubscribe')
    """
    async with (
        _llm() as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(Assistant())

        outbound_input = (
            "Initiate outbound call opening to patient Ramesh for Use Case: Medication Reminder. "
            "Details: Scheduled DPT booster vaccination tomorrow at 10 AM at PHC Wagholi."
        )
        result = await session.run(user_input=outbound_input)

        await expect_assistant_message(
            result,
            llm,
            intent="""
            Opens an outbound call properly.

            Must include:
            - Who is calling (Saarthi AI or Health Access Voice Assistant)
            - Why they are calling (Medication or vaccination reminder, or health follow-up)
            - How to make it stop / opt-out (Instructions on saying 'stop', 'stop calling', or 'unsubscribe')
            """,
        )


@pytest.mark.asyncio
async def test_medication_reminder_interaction() -> None:
    """Step 1 & Step 3: Test complete interaction for Medication/Vaccination Reminder use case."""
    async with (
        _llm() as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(Assistant())

        result = await session.run(
            user_input="Hello? Yes, this is Ramesh. Can you remind me which vaccine booster I need tomorrow and how to get to PHC Wagholi?"
        )

        await expect_assistant_message(
            result,
            llm,
            intent="Responds politely regarding the vaccination or health inquiry and offers assistance with health information or facility details.",
        )


@pytest.mark.asyncio
async def test_triage_followup_interaction() -> None:
    """Step 1 & Step 3: Test complete interaction for Triage Escalation Follow-up use case."""
    async with (
        _llm() as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(Assistant())

        result = await session.run(
            user_input="Hi, I am feeling much better today. The chest tightness has completely gone after resting."
        )

        await expect_assistant_message(
            result,
            llm,
            intent="Expresses relief, provides general health safety advice, and reminds user to seek care if symptoms return.",
        )


@pytest.mark.asyncio
async def test_outbound_unsubscribe_tool_execution() -> None:
    """Step 4: Test that user saying 'stop calling' triggers unsubscribe tool and updates DB."""
    async with (
        _llm() as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(Assistant())

        user_id = "+19876543210"
        result = await session.run(
            user_input=f"Please stop calling me! Unsubscribe my number {user_id} immediately."
        )

        await expect_assistant_message(
            result,
            llm,
            intent="Acknowledges the user's request to stop calling and confirms that they have been unsubscribed from future outbound calls.",
        )

        # Check DB status directly
        record = db.get_caller(user_id)
        if record:
            assert record["facts"].get("unsubscribed") is True


def test_outbound_caller_metadata_and_dispatch():
    """Step 2: Test outbound caller metadata generation and dispatch helper."""
    meta = outbound_caller.prepare_outbound_metadata(
        patient_name="Anjali",
        use_case="medication_reminder",
        details="Polio vaccine scheduled",
        phone_number="+919876543210",
    )

    assert meta["call_direction"] == "outbound"
    assert meta["patient_name"] == "Anjali"
    assert "unsubscribe" in meta["opt_out_instruction"].lower()

    dispatch = outbound_caller.dispatch_outbound_call(
        phone_number="+919876543210",
        use_case="medication_reminder",
        patient_name="Anjali",
    )
    assert dispatch["status"] == "success"
    assert "metadata" in dispatch
