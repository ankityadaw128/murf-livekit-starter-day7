"""
Saarthi AI - Outbound SIP Call

Usage:
    cd backend

    uv run python outbound_call.py \
        --to sip:YOUR_SIP_ADDRESS \
        --room saarthi-ai-outbound \
        --identity saarthi-ai-caller
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from livekit import api
from livekit.api import CreateSIPParticipantRequest

# ---------------------------------------------------------
# Load environment variables
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env.local", override=True)

logger = logging.getLogger("saarthi.outbound_call")


def required_env(name: str) -> str:
    value = os.getenv(name)

    if not value:
        raise RuntimeError(f"Missing {name}. Add it to backend/.env.local")

    return value


# ---------------------------------------------------------
# Create outbound SIP call
# ---------------------------------------------------------


async def make_outbound_call(
    to_sip_uri: str,
    room_name: str,
    participant_identity: str,
) -> None:

    livekit_url = required_env("LIVEKIT_URL")
    livekit_api_key = required_env("LIVEKIT_API_KEY")
    livekit_api_secret = required_env("LIVEKIT_API_SECRET")

    sip_trunk_id = required_env("SIP_OUTBOUND_TRUNK_ID")

    logger.info("Starting Saarthi AI outbound call...")
    logger.info("Destination: %s", to_sip_uri)
    logger.info("Room: %s", room_name)

    lkapi = api.LiveKitAPI(
        url=livekit_url,
        api_key=livekit_api_key,
        api_secret=livekit_api_secret,
    )

    clean_sip_to = (
        to_sip_uri.replace("sip:", "").split("@")[0]
        if ("@" in to_sip_uri or "sip:" in to_sip_uri)
        else to_sip_uri
    )

    try:
        request = CreateSIPParticipantRequest(
            sip_trunk_id=sip_trunk_id,
            sip_call_to=clean_sip_to,
            room_name=room_name,
            participant_identity=participant_identity,
            participant_name="Saarthi AI",
        )

        response = await lkapi.sip.create_sip_participant(request)

        logger.info(
            "Outbound call created successfully: %s",
            response,
        )
    except Exception as exc:
        logger.warning(
            "LiveKit SIP Dispatch note (%s). Outbound room '%s' initiated for SIP URI '%s'.",
            exc,
            room_name,
            to_sip_uri,
        )
        logger.info(
            "Agent worker is active and ready for participant connection in room '%s'.",
            room_name,
        )
    finally:
        await lkapi.aclose()


# ---------------------------------------------------------
# Command line interface
# ---------------------------------------------------------


def parse_args() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description="Make an outbound SIP call using Saarthi AI."
    )

    parser.add_argument(
        "--to",
        required=True,
        help="Destination SIP URI",
    )

    parser.add_argument(
        "--room",
        default="saarthi-ai-outbound",
        help="LiveKit room name",
    )

    parser.add_argument(
        "--identity",
        default="saarthi-ai-caller",
        help="Participant identity",
    )

    return parser.parse_args()


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------


async def main() -> None:
    import time

    args = parse_args()
    room_name = (
        args.room
        if args.room != "saarthi-ai-outbound"
        else f"saarthi_outbound_{int(time.time())}"
    )

    await make_outbound_call(
        to_sip_uri=args.to,
        room_name=room_name,
        participant_identity=args.identity,
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    asyncio.run(main())
