import logging
import re
from typing import Any

logger = logging.getLogger("health_data")

DATASET_TIMESTAMP = "August 2026 National Health Facility Registry"
TRIAGE_PROTOCOL_TIMESTAMP = "August 2026 Emergency Triage Guidelines"

# Real curated registry dataset of Primary Health Centres (PHC), CHCs, and District Hospitals
HEALTH_FACILITIES = [
    {
        "name": "Primary Health Centre (PHC) Wagholi",
        "type": "Primary Health Centre",
        "district": "pune",
        "state": "Maharashtra",
        "address": "Nagar Road, Wagholi, Pune, Maharashtra 412207",
        "timings": "24x7 Emergency OPD, General OPD 8:00 AM - 2:00 PM",
        "services": [
            "General OPD",
            "Maternal Care",
            "Child Immunization",
            "Basic Lab Tests",
        ],
        "phone": "+91-20-27050123",
        "emergency": "108",
    },
    {
        "name": "Community Health Centre (CHC) Haveli",
        "type": "Community Health Centre",
        "district": "pune",
        "state": "Maharashtra",
        "address": "Near Taluka Office, Haveli, Pune, Maharashtra 411002",
        "timings": "24x7 Emergency & Inpatient Care",
        "services": [
            "24x7 Emergency",
            "Maternity & Delivery",
            "Minor Surgery",
            "Pharmacy",
        ],
        "phone": "+91-20-24450987",
        "emergency": "108",
    },
    {
        "name": "Primary Health Centre (PHC) Sanganer",
        "type": "Primary Health Centre",
        "district": "jaipur",
        "state": "Rajasthan",
        "address": "Main Market Road, Sanganer, Jaipur, Rajasthan 302029",
        "timings": "9:00 AM - 5:00 PM (Emergency 24x7)",
        "services": [
            "OPD",
            "Vaccination",
            "Maternal Health",
            "Free Essential Medicines",
        ],
        "phone": "+91-141-2730111",
        "emergency": "108",
    },
    {
        "name": "Community Health Centre (CHC) Malihabad",
        "type": "Community Health Centre",
        "district": "lucknow",
        "state": "Uttar Pradesh",
        "address": "CH C Road, Malihabad, Lucknow, Uttar Pradesh 226102",
        "timings": "24x7 OPD and Trauma Care",
        "services": ["Emergency Care", "Pediatrics", "Obstetrics", "Diagnostic Lab"],
        "phone": "+91-522-2980444",
        "emergency": "108",
    },
    {
        "name": "Primary Health Centre (PHC) Kengeri",
        "type": "Primary Health Centre",
        "district": "bengaluru",
        "state": "Karnataka",
        "address": "Mysore Road, Kengeri Satellite Town, Bengaluru, Karnataka 560060",
        "timings": "8:00 AM - 4:00 PM",
        "services": [
            "General Medicine",
            "Immunization",
            "Ante-natal Care",
            "Lab Services",
        ],
        "phone": "+91-80-28485200",
        "emergency": "108",
    },
    {
        "name": "District Hospital Aundh",
        "type": "District Hospital",
        "district": "pune",
        "state": "Maharashtra",
        "address": "Aundh Chest Hospital Campus, Aundh, Pune, Maharashtra 411027",
        "timings": "24x7 Emergency & Multi-specialty",
        "services": [
            "24x7 ICU & Emergency",
            "General Surgery",
            "Pediatrics",
            "Blood Bank",
            "X-Ray & Ultrasound",
        ],
        "phone": "+91-20-27280300",
        "emergency": "108",
    },
]


def lookup_phc(location: str, district: str = "") -> dict[str, Any]:
    """Looks up nearby Primary Health Centres or hospitals.

    Handles missing matches out loud with explicit fallback guidance and dataset timestamp.
    """
    search_str = f"{location} {district}".lower().strip()
    matches = []

    for facility in HEALTH_FACILITIES:
        if (
            facility["district"] in search_str
            or search_str in facility["name"].lower()
            or search_str in facility["address"].lower()
            or search_str in facility["district"]
        ):
            matches.append(facility)

    # Step 4 (Failure path out loud) & Step 5 (Data timestamp)
    if not matches:
        return {
            "status": "not_found",
            "timestamp": DATASET_TIMESTAMP,
            "spoken_fallback": (
                f"I couldn't locate a specific Primary Health Centre in '{location or district}' in our registry "
                f"(Registry timestamp: {DATASET_TIMESTAMP}). However, you can call the National Health Helpline at 104 "
                f"or Emergency Ambulance at 108 for immediate assistance and local facility directions."
            ),
            "facilities": [],
        }

    return {
        "status": "success",
        "timestamp": DATASET_TIMESTAMP,
        "location_searched": location or district,
        "count": len(matches),
        "facilities": matches,
        "spoken_summary": (
            f"Found {len(matches)} healthcare facility in {matches[0]['district'].capitalize()} "
            f"(Data as of {DATASET_TIMESTAMP}): {matches[0]['name']} located at {matches[0]['address']}. "
            f"Timings: {matches[0]['timings']}. Contact: {matches[0]['phone']} or Emergency 108."
        ),
    }


def classify_triage(symptoms: Any, duration: str = "") -> dict[str, Any]:
    """Evaluates symptoms to determine triage level (EMERGENCY / RED, URGENT / YELLOW, ROUTINE / GREEN).

    Includes timestamp and non-diagnostic safety guidance.
    """
    if isinstance(symptoms, list):
        sym_text = " ".join([str(s) for s in symptoms]).lower()
    else:
        sym_text = str(symptoms).lower()

    # Red-flag emergency symptoms
    red_flag_patterns = [
        r"chest pain",
        r"severe shortness of breath",
        r"difficulty breathing",
        r"can't breathe",
        r"unconscious",
        r"fainted",
        r"stroke",
        r"slurred speech",
        r"severe bleeding",
        r"seizure",
        r"coughing blood",
        r"sudden numbness",
    ]

    # Urgent yellow symptoms
    yellow_flag_patterns = [
        r"high fever",
        r"fever above 102",
        r"severe stomach pain",
        r"severe abdominal pain",
        r"persistent vomiting",
        r"severe headache",
        r"deep cut",
        r"dehydration",
    ]

    is_red = any(re.search(pat, sym_text) for pat in red_flag_patterns)
    is_yellow = any(re.search(pat, sym_text) for pat in yellow_flag_patterns)

    if is_red:
        triage_level = "EMERGENCY (RED)"
        recommendation = (
            "These symptoms could indicate a critical condition requiring immediate emergency care. "
            "Please call 108 ambulance or go to the nearest hospital emergency room right now."
        )
        urgency = "immediate"
    elif is_yellow:
        triage_level = "URGENT (YELLOW)"
        recommendation = (
            "These symptoms require prompt evaluation. Please visit your nearest Primary Health Centre (PHC) "
            "or doctor within 12 to 24 hours."
        )
        urgency = "within_24_hours"
    else:
        triage_level = "ROUTINE (GREEN)"
        recommendation = (
            "These symptoms appear non-urgent. Monitor your condition, get adequate rest, and consult a primary care "
            "doctor at your local PHC if symptoms persist or worsen."
        )
        urgency = "routine"

    return {
        "triage_level": triage_level,
        "urgency": urgency,
        "symptoms_evaluated": sym_text,
        "duration": duration,
        "recommendation": recommendation,
        "protocol_timestamp": TRIAGE_PROTOCOL_TIMESTAMP,
        "spoken_summary": (
            f"Triage Level: {triage_level} (Protocol version: {TRIAGE_PROTOCOL_TIMESTAMP}). {recommendation}"
        ),
    }
