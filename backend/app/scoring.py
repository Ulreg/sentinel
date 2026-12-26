# Deterministic, explainable MVP scoring. Weights follow the product specification.
SERVICE_RULES = {
    "web_application_pentest": ["customer_portal", "webshop", "booking_platform", "login"],
    "api_pentest": ["api", "integration", "mobile_app"],
    "external_infrastructure_pentest": ["public_digital_service", "multiple_locations", "new_digital_project"],
    "cloud_m365_assessment": ["cloud_migration", "cloud_project", "m365_signal"],
    "active_directory_pentest": ["windows_environment", "hybrid_infrastructure", "internal_it"],
    "internal_network_pentest": ["multiple_locations", "production_site", "internal_it"],
    "full_infrastructure_pentest": ["hybrid_infrastructure", "multiple_locations", "complex_digital_profile"],
}
INTENT_TYPES = {"new_digital_project": 25, "security_compliance": 25,
                "customer_requirement_tender": 20, "it_hiring": 15, "growth_investment": 15}

def calculate_scores(company, observations):
    signals = {o.signal_type for o in observations if o.classification == "observed_fact"}
    # Company fit: conservative defaults; unknowns do not count as negative evidence.
    size = 20 if company.employee_count and 5 <= company.employee_count <= 249 else (
        12 if company.employee_count and 1 <= company.employee_count <= 4 else 8)
    digital = min(25, 5 + 5 * len(signals.intersection({
        "customer_portal","webshop","booking_platform","api","integration",
        "public_digital_service","cloud_project","multiple_locations","production_site"
    })))
    service_match = min(20, 5 * sum(bool(signals.intersection(set(v))) for v in SERVICE_RULES.values()))
    economic = 12 if company.employee_count and 10 <= company.employee_count <= 249 else 8
    compliance = 10 if "security_compliance" in signals or "customer_requirement_tender" in signals else 3
    data_quality = min(10, 3 + (3 if company.website else 0) + (2 if company.industry else 0) + (2 if company.employee_count is not None else 0))
    fit = min(100, size + digital + service_match + economic + compliance + data_quality)

    intent = sum(weight for signal, weight in INTENT_TYPES.items() if signal in signals)
    confidence = round(100 * (sum(o.confidence for o in observations) / len(observations))) if observations else 20
    confidence = min(100, max(0, confidence))
    return fit, min(100, intent), confidence

def build_opportunities(observations, fit, intent, confidence):
    signals = {o.signal_type for o in observations if o.classification == "observed_fact"}
    result = []
    for service, triggers in SERVICE_RULES.items():
        matched = sorted(signals.intersection(set(triggers)))
        if matched:
            result.append({
                "service_type": service,
                "fit_score": min(100, round(fit * 0.65 + min(100, len(matched)*20) * 0.35)),
                "buying_intent_score": intent,
                "confidence_score": confidence,
                "evidence_ids": [o.id for o in observations if o.signal_type in matched],
                "rationale": "Observed signals: " + ", ".join(matched)
            })
    return result
