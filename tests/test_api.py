import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# --- /api/certificates ---

def test_certificates_returns_all(client):
    r = client.get("/api/certificates")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data) == 3


def test_certificates_normalized_fields(client):
    r = client.get("/api/certificates")
    cert = next(c for c in r.get_json() if c["id"] == "cert_1")
    assert cert["days_until_expiry"] == 25
    assert cert["status"] == "expiring_soon"


def test_certificates_valid_status(client):
    r = client.get("/api/certificates")
    cert = next(c for c in r.get_json() if c["id"] == "cert_3")
    assert cert["status"] == "valid"


def test_certificates_expiring_soon_status(client):
    r = client.get("/api/certificates")
    cert = next(c for c in r.get_json() if c["id"] == "cert_2")
    assert cert["status"] == "expiring_soon"
    assert cert["days_until_expiry"] == 5


# --- /api/findings ---

def test_findings_astro(client):
    r = client.get("/api/findings?domain=astro.com")
    assert r.status_code == 200
    data = r.get_json()
    assert data["domain"] == "astro.com"
    findings = data["findings"]
    assert len(findings) == 1
    assert findings[0]["certificate_id"] == "cert_1"
    assert findings[0]["code"] == "EXPIRING_SOON"
    assert findings[0]["severity"] == "warning"
    assert findings[0]["message"] == "Certificate expires in 25 days"


def test_findings_api_astro_no_findings(client):
    r = client.get("/api/findings?domain=api.astro.com")
    assert r.status_code == 200
    data = r.get_json()
    assert data["domain"] == "api.astro.com"
    assert data["findings"] == []


def test_findings_evil(client):
    r = client.get("/api/findings?domain=evil.com")
    assert r.status_code == 200
    data = r.get_json()
    findings = data["findings"]
    assert len(findings) == 3
    codes = [f["code"] for f in findings]
    assert "UNTRUSTED_ISSUER" in codes
    assert "BAD_SPKI_PIN" in codes
    assert "EXPIRING_SOON" in codes
    assert all(f["certificate_id"] == "cert_2" for f in findings)

    untrusted = next(f for f in findings if f["code"] == "UNTRUSTED_ISSUER")
    assert untrusted["severity"] == "critical"
    assert untrusted["message"] == "Issuer Unknown CA is not allowed"

    bad_pin = next(f for f in findings if f["code"] == "BAD_SPKI_PIN")
    assert bad_pin["severity"] == "critical"

    expiring = next(f for f in findings if f["code"] == "EXPIRING_SOON")
    assert expiring["severity"] == "warning"
    assert expiring["message"] == "Certificate expires in 5 days"


def test_findings_no_match(client):
    r = client.get("/api/findings?domain=evilastro.com")
    assert r.status_code == 200
    assert r.get_json()["findings"] == []


def test_findings_specific_subdomain_does_not_include_sibling_subdomain(client):
    r = client.get("/api/findings?domain=www.astro.com")
    assert r.status_code == 200
    data = r.get_json()
    ids = [f["certificate_id"] for f in data["findings"]]
    assert "cert_3" not in ids


def test_findings_missing_domain(client):
    r = client.get("/api/findings")
    assert r.status_code == 400
