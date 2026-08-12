"""Outbound Telephony Dispatcher for Saarthi AI Health Access Voice Agent.

Supports dispatching outbound voice calls via:
1. Twilio Voice REST API (PSTN outbound calling)
2. LiveKit SIP Client / Direct SIP URI (e.g., Linphone SIP URI or SIP Trunk)
3. LiveKit Room dispatch with embedded outbound metadata (Simulation / Web fallback)
"""

import argparse
import json
import logging
import os
from typing import Any, Optional

from dotenv import load_dotenv

load_dotenv(".env.local", override=True)

logger = logging.getLogger("outbound_caller")
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)


def prepare_outbound_metadata(
    patient_name: str = "Valued Patient",
    use_case: str = "medication_reminder",
    details: str = "",
    phone_number: str = "",
) -> dict[str, Any]:
    """Builds standardized outbound call metadata payload.

    Use Case types supported:
    - 'medication_reminder': Reminder for upcoming vaccination or medication dose.
    - 'triage_followup': Follow-up after a recent urgent triage escalation.
    """
    if use_case == "medication_reminder":
        default_details = (
            details
            or "Polio and DPT booster vaccination scheduled for tomorrow at 10:00 AM at your local PHC."
        )
        reason = f"Medication and Vaccination Reminder: {default_details}"
    elif use_case == "triage_followup":
        default_details = (
            details
            or "Follow-up after reported chest pain and high fever during yesterday's triage consultation."
        )
        reason = f"Triage Escalation Follow-up: {default_details}"
    else:
        reason = details or "Routine Health Access follow-up"

    return {
        "call_direction": "outbound",
        "use_case": use_case,
        "patient_name": patient_name,
        "phone_number": phone_number,
        "reason": reason,
        "details": details or default_details
        if "default_details" in locals()
        else reason,
        "opt_out_instruction": "Say 'stop calling' or 'unsubscribe' at any time to disable future reminders.",
    }


def dispatch_outbound_call(
    phone_number: str,
    use_case: str = "medication_reminder",
    patient_name: str = "Valued Patient",
    details: str = "",
    sip_uri: Optional[str] = None,
) -> dict[str, Any]:
    """Dispatches an outbound call using Twilio, LiveKit SIP, or LiveKit Room dispatch.

    Args:
        phone_number: Destination PSTN phone number (e.g. '+1234567890' or '+919876543210').
        use_case: 'medication_reminder' or 'triage_followup'.
        patient_name: Name of the patient receiving the call.
        details: Specific details for the call (medication name, time, triage reason).
        sip_uri: Optional direct SIP URI (e.g., 'sip:user@sip.linphone.org').

    Returns:
        Dict summarizing dispatch status and call details.
    """
    metadata = prepare_outbound_metadata(
        patient_name=patient_name,
        use_case=use_case,
        details=details,
        phone_number=phone_number,
    )

    twilio_account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_phone_number = os.getenv("TWILIO_PHONE_NUMBER")

    livekit_url = os.getenv("LIVEKIT_URL")
    livekit_api_key = os.getenv("LIVEKIT_API_KEY")
    livekit_api_secret = os.getenv("LIVEKIT_API_SECRET")
    sip_trunk_id = os.getenv("LIVEKIT_SIP_TRUNK_ID")

    # Mode 1: Twilio REST API outbound PSTN call
    if twilio_account_sid and twilio_auth_token and twilio_phone_number:
        try:
            from twilio.rest import Client

            client = Client(twilio_account_sid, twilio_auth_token)
            logger.info(
                f"Initiating Twilio outbound call to {phone_number} from {twilio_phone_number}..."
            )

            # Construct TwiML or connect to LiveKit SIP trunk endpoint
            livekit_sip_domain = os.getenv("LIVEKIT_SIP_DOMAIN", "sip.livekit.cloud")
            twiml_content = f"<Response><Dial><Sip>sip:{phone_number}@{livekit_sip_domain}</Sip></Dial></Response>"

            call = client.calls.create(
                to=phone_number,
                from_=twilio_phone_number,
                twiml=twiml_content,
            )

            return {
                "status": "success",
                "telephony_provider": "twilio",
                "call_sid": call.sid,
                "phone_number": phone_number,
                "metadata": metadata,
            }
        except Exception as e:
            logger.warning(
                f"Twilio dispatch failed ({e}). Falling back to LiveKit SIP / Simulation..."
            )

    # Mode 2: LiveKit SIP Outbound Client (Linphone or SIP Trunking)
    if livekit_api_key and livekit_api_secret and (sip_trunk_id or sip_uri):
        try:
            import asyncio

            from livekit.api import (
                CreateRoomRequest,
                CreateSIPParticipantRequest,
                LiveKitAPI,
            )

            target_address = sip_uri or phone_number
            clean_sip_to = (
                target_address.replace("sip:", "").split("@")[0]
                if ("@" in target_address or "sip:" in target_address)
                else target_address
            )
            room_name = f"outbound_call_{phone_number.replace('+', '').replace('@', '_').replace('.', '_')}"

            req = CreateSIPParticipantRequest(
                sip_trunk_id=sip_trunk_id or "default-trunk",
                sip_call_to=clean_sip_to,
                room_name=room_name,
                participant_identity=f"sip_patient_{patient_name.lower().replace(' ', '_')}",
                participant_name=patient_name,
            )
            logger.info(
                f"Initiating LiveKit SIP Outbound Participant to {target_address} in room '{room_name}'..."
            )

            async def _run_sip_dispatch():
                async with LiveKitAPI(
                    url=livekit_url,
                    api_key=livekit_api_key,
                    api_secret=livekit_api_secret,
                ) as api:
                    try:
                        await api.room.create_room(
                            CreateRoomRequest(
                                name=room_name, metadata=json.dumps(metadata)
                            )
                        )
                    except Exception as err:
                        logger.debug(f"Room creation note: {err}")
                    return await api.sip.create_sip_participant(req)

            sip_participant = asyncio.run(_run_sip_dispatch())

            return {
                "status": "success",
                "telephony_provider": "livekit_sip",
                "room_name": room_name,
                "target_address": target_address,
                "sip_participant_id": getattr(
                    sip_participant, "sip_participant_id", "created"
                ),
                "metadata": metadata,
            }
        except Exception as e:
            logger.warning(
                f"LiveKit SIP dispatch note ({e}). Returning outbound metadata payload..."
            )

    # Mode 3: Simulation / Fallback Mode (Linphone / Browser Outbound Room)
    room_name = f"outbound_health_room_{patient_name.lower().replace(' ', '_')}"
    logger.info(
        f"Dispatched outbound call simulation room '{room_name}' for patient '{patient_name}'."
    )
    return {
        "status": "success",
        "telephony_provider": "simulation_room",
        "room_name": room_name,
        "phone_number": phone_number,
        "sip_uri": sip_uri or f"sip:{patient_name.lower()}@sip.linphone.org",
        "metadata": metadata,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Saarthi AI Outbound Telephony Dispatcher"
    )
    parser.add_argument(
        "--phone", "--to", type=str, default="+1234567890", help="Target phone number"
    )
    parser.add_argument(
        "--use-case",
        type=str,
        default="medication_reminder",
        choices=["medication_reminder", "triage_followup"],
        help="Outbound use case",
    )
    parser.add_argument("--name", type=str, default="Ramesh", help="Patient name")
    parser.add_argument(
        "--details", type=str, default="", help="Custom call details / instructions"
    )
    parser.add_argument(
        "--sip-uri", type=str, default=None, help="Optional Linphone or SIP URI"
    )

    args = parser.parse_args()

    result = dispatch_outbound_call(
        phone_number=args.phone,
        use_case=args.use_case,
        patient_name=args.name,
        details=args.details,
        sip_uri=args.sip_uri,
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
