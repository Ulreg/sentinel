from types import SimpleNamespace
from app.scoring import calculate_scores

def test_scores_are_bounded():
    company = SimpleNamespace(employee_count=25, website="https://example.dk", industry="IT")
    observations = [SimpleNamespace(signal_type="customer_portal", classification="observed_fact", confidence=.8)]
    fit, intent, confidence = calculate_scores(company, observations)
    assert 0 <= fit <= 100
    assert 0 <= intent <= 100
    assert 0 <= confidence <= 100
