import health_data


def test_lookup_phc_success():
    """Step 1 & Step 5: Test PHC lookup returns real facility data and registry timestamp."""
    result = health_data.lookup_phc(location="Wagholi", district="Pune")
    assert result["status"] == "success"
    assert result["count"] >= 1
    assert "Wagholi" in result["facilities"][0]["name"]
    assert "August 2026" in result["timestamp"]
    assert "August 2026" in result["spoken_summary"]


def test_lookup_phc_failure_out_loud():
    """Step 4: Test failure path out loud when location is not in registry."""
    result = health_data.lookup_phc(
        location="NonExistentVillageXYZ", district="Unknown"
    )
    assert result["status"] == "not_found"
    assert "spoken_fallback" in result
    # Must speak useful guidance (104 / 108 helpline) out loud
    assert "104" in result["spoken_fallback"] or "108" in result["spoken_fallback"]
    assert "August 2026" in result["spoken_fallback"]


def test_triage_symptoms_emergency_red():
    """Step 1: Test emergency red-flag triage classification."""
    result = health_data.classify_triage(
        symptoms="sudden severe chest pain and difficulty breathing"
    )
    assert result["triage_level"] == "EMERGENCY (RED)"
    assert result["urgency"] == "immediate"
    assert "108" in result["spoken_summary"]
    assert "August 2026" in result["protocol_timestamp"]


def test_triage_symptoms_urgent_yellow():
    """Step 1: Test urgent yellow triage classification."""
    result = health_data.classify_triage(
        symptoms="high fever and severe abdominal pain"
    )
    assert result["triage_level"] == "URGENT (YELLOW)"
    assert result["urgency"] == "within_24_hours"
    assert "Primary Health Centre" in result["spoken_summary"]


def test_triage_symptoms_routine_green():
    """Step 1: Test routine green triage classification."""
    result = health_data.classify_triage(
        symptoms="mild cough and runny nose for 2 days"
    )
    assert result["triage_level"] == "ROUTINE (GREEN)"
    assert result["urgency"] == "routine"
