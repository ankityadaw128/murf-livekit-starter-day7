"""Provision open Inbound/Outbound SIP Dispatch Rules for Linphone on LiveKit Cloud."""

import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env.local", override=True)

logger = logging.getLogger("sip_setup")
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)


async def setup_open_sip_rules():
    url = os.getenv("LIVEKIT_URL")
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")

    from livekit.api import (
        CreateSIPDispatchRuleRequest,
        LiveKitAPI,
        SIPDispatchRule,
        SIPDispatchRuleIndividual,
    )

    logger.info(f"Connecting to LiveKit Server: {url}")
    async with LiveKitAPI(url=url, api_key=api_key, api_secret=api_secret) as lkapi:
        try:
            # Create an open individual dispatch rule for all inbound SIP calls
            rule_resp = await lkapi.sip.create_dispatch_rule(
                CreateSIPDispatchRuleRequest(
                    name="open-linphone-dispatch-rule",
                    rule=SIPDispatchRule(
                        dispatch_rule_individual=SIPDispatchRuleIndividual(
                            room_prefix="linphone-call-",
                        )
                    ),
                )
            )
            logger.info(
                f"Successfully created Open SIP Dispatch Rule: {rule_resp.sip_dispatch_rule_id}"
            )
        except Exception as e:
            logger.warning(f"SIP Rule Creation Note: {e}")


if __name__ == "__main__":
    asyncio.run(setup_open_sip_rules())
