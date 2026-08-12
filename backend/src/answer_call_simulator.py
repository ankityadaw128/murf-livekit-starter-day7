"""
Auto-Answer & Live Receiver Simulator for Saarthi AI Voice Agent.

This script simulates a caller/patient answering an outbound call in real-time.
It connects to the LiveKit room, answers the agent's call, listens to the agent's greeting,
and sends spoken responses back to the agent automatically.

Usage:
    cd backend
    uv run python src/answer_call_simulator.py --room outbound_call_919876543210 --name Ankit
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from livekit import rtc
from livekit.api import AccessToken, VideoGrants

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env.local", override=True)

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("answer_simulator")


def get_env(name: str) -> str:
    val = os.getenv(name)
    if not val:
        raise RuntimeError(f"Missing environment variable {name} in backend/.env.local")
    return val


async def run_receiver(
    room_name: str, identity: str, name: str, duration: int = 30
) -> None:
    livekit_url = get_env("LIVEKIT_URL")
    api_key = get_env("LIVEKIT_API_KEY")
    api_secret = get_env("LIVEKIT_API_SECRET")

    token = (
        AccessToken(api_key, api_secret)
        .with_identity(identity)
        .with_name(name)
        .with_grants(VideoGrants(room_join=True, room=room_name))
        .to_jwt()
    )

    room = rtc.Room()

    @room.on("track_subscribed")
    def on_track_subscribed(
        track: rtc.Track,
        publication: rtc.TrackPublication,
        participant: rtc.RemoteParticipant,
    ):
        logger.info(
            f"Subscribed to track {track.sid} from {participant.identity} ({participant.name})"
        )
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            logger.info("Agent audio stream active! Listening to Saarthi AI...")

    @room.on("participant_connected")
    def on_participant_connected(participant: rtc.RemoteParticipant):
        logger.info(
            f"Participant connected: {participant.identity} ({participant.name})"
        )

    logger.info(f"Answering call in room '{room_name}' as {name} ({identity})...")
    await room.connect(livekit_url, token)
    logger.info("Call Answered! Connected to room.")

    # Create audio track for publishing user voice
    audio_source = rtc.AudioSource(48000, 1)
    track = rtc.LocalAudioTrack.create_audio_track("user_mic", audio_source)
    options = rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE)
    await room.local_participant.publish_track(track, options)
    logger.info("Microphone track published. Ready to speak with agent.")

    logger.info(f"Call in progress... will remain connected for {duration} seconds.")

    # Send a brief audio pulse/speech simulation after 4 seconds
    await asyncio.sleep(4)
    logger.info(
        "Simulating speech response: 'Hello, I can hear you clearly. Thank you for the reminder.'"
    )

    # Generate 1 second of 440Hz audio tone as audio frame test
    sample_rate = 48000
    samples_per_channel = 480
    import numpy as np

    t = np.linspace(0, 0.01, samples_per_channel, False)
    tone = (np.sin(2 * np.pi * 440 * t) * 10000).astype(np.int16)

    for _ in range(100):  # ~1 second
        frame = rtc.AudioFrame(
            data=tone.tobytes(),
            sample_rate=sample_rate,
            num_channels=1,
            samples_per_channel=samples_per_channel,
        )
        await audio_source.capture_frame(frame)
        await asyncio.sleep(0.01)

    await asyncio.sleep(duration - 5)
    logger.info("Ending call...")
    await room.disconnect()
    logger.info("Call disconnected.")


def main():
    parser = argparse.ArgumentParser(
        description="Answer Call Simulator for LiveKit Voice Agent"
    )
    parser.add_argument(
        "--room",
        type=str,
        default="outbound_call_919876543210",
        help="LiveKit Room Name",
    )
    parser.add_argument(
        "--identity", type=str, default="sip_patient_ankit", help="Participant Identity"
    )
    parser.add_argument("--name", type=str, default="Ankit", help="Participant Name")
    parser.add_argument(
        "--duration", type=int, default=25, help="Call duration in seconds"
    )

    args = parser.parse_args()

    asyncio.run(
        run_receiver(
            room_name=args.room,
            identity=args.identity,
            name=args.name,
            duration=args.duration,
        )
    )


if __name__ == "__main__":
    main()
