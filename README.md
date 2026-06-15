# Live Coding Task: Certificate Watch API

## Overview

You are given a small Flask application and a set of certificate fixture records.

Your goal is to implement two API endpoints that expose normalized certificate data and certificate policy findings.

The task is intentionally simplified and designed to be completed within **20–30 minutes**.

---

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest
```

Run application:

```bash
flask --app app run
```

The application will be available at:

```text
http://localhost:5000
```

---

## Project Structure

```text
.
├── app.py
├── requirements.txt
├── fixtures
│   └── certificates.json
└── tests
    └── test_api.py
```

---

## Fixture Format

The file `fixtures/certificates.json` contains certificate records.

Example:

```json
[
  {
    "id": "cert_1",
    "subject": "CN=astro.com",
    "issuer": "Let's Encrypt",
    "domains": ["astro.com", "www.astro.com"],
    "not_after": "2026-07-10",
    "spki_pin": "pin-good-1"
  }
]
```

---

## Fixed Current Date

For deterministic results, use the following date:

```python
from datetime import date

TODAY = date(2026, 6, 15)
```

Do not use `date.today()`.

---

# Task 1

## Implement

```http
GET /api/certificates
```

Return all certificates with normalized fields.

### Example Response

```json
[
  {
    "id": "cert_1",
    "subject": "CN=astro.com",
    "issuer": "Let's Encrypt",
    "domains": ["astro.com", "www.astro.com"],
    "not_after": "2026-07-10",
    "days_until_expiry": 25,
    "status": "expiring_soon"
  }
]
```

---

## Status Rules

### expired

Certificate expiration date is before TODAY.

```python
not_after < TODAY
```

### expiring_soon

Certificate expires in 30 days or less.

```python
days_until_expiry <= 30
```

### valid

All other certificates.

---

# Task 2

## Implement

```http
GET /api/findings?domain=<domain>
```

Return policy findings for certificates matching the requested domain.

---

## Domain Matching Rules

A certificate matches if any certificate domain:

* equals the requested domain
* is a subdomain of the requested domain

Examples:

For:

```text
astro.com
```

Matching domains:

```text
astro.com
www.astro.com
api.astro.com
```

Not matching:

```text
evilastro.com
```

---

## Allowed Issuers

```python
ALLOWED_ISSUERS = [
    "Let's Encrypt",
    "Google Trust Services"
]
```

---

## Allowed SPKI Pins

```python
ALLOWED_PINS = [
    "pin-good-1",
    "pin-good-2"
]
```

---

## Finding Types

### UNTRUSTED_ISSUER

Issuer is not in the allowed list.

### BAD_SPKI_PIN

SPKI pin is not in the allowed list.

### EXPIRING_SOON

Certificate expires in 30 days or less.

### EXPIRED

Certificate is already expired.

---

## Severity Rules

### critical

Used for:

```text
UNTRUSTED_ISSUER
BAD_SPKI_PIN
EXPIRED
```

### warning

Used for:

```text
EXPIRING_SOON
```

---

## Example Response

```json
{
  "domain": "astro.com",
  "findings": [
    {
      "certificate_id": "cert_1",
      "severity": "warning",
      "code": "EXPIRING_SOON",
      "message": "Certificate expires in 25 days"
    }
  ]
}
```

---

# Expected Behavior

## Request

```http
GET /api/findings?domain=api.astro.com
```

Response:

```json
{
  "domain": "api.astro.com",
  "findings": []
}
```

---

## Request

```http
GET /api/findings?domain=evil.com
```

Response:

```json
{
  "domain": "evil.com",
  "findings": [
    {
      "certificate_id": "cert_2",
      "severity": "critical",
      "code": "UNTRUSTED_ISSUER",
      "message": "Issuer Unknown CA is not allowed"
    },
    {
      "certificate_id": "cert_2",
      "severity": "critical",
      "code": "BAD_SPKI_PIN",
      "message": "SPKI pin is not allowed"
    },
    {
      "certificate_id": "cert_2",
      "severity": "warning",
      "code": "EXPIRING_SOON",
      "message": "Certificate expires in 5 days"
    }
  ]
}
```

---

# Example Fixture Data

```json
[
  {
    "id": "cert_1",
    "subject": "CN=astro.com",
    "issuer": "Let's Encrypt",
    "domains": ["astro.com", "www.astro.com"],
    "not_after": "2026-07-10",
    "spki_pin": "pin-good-1"
  },
  {
    "id": "cert_2",
    "subject": "CN=evil.com",
    "issuer": "Unknown CA",
    "domains": ["evil.com"],
    "not_after": "2026-06-20",
    "spki_pin": "pin-bad"
  },
  {
    "id": "cert_3",
    "subject": "CN=api.astro.com",
    "issuer": "Let's Encrypt",
    "domains": ["api.astro.com"],
    "not_after": "2026-12-01",
    "spki_pin": "pin-good-2"
  }
]
```

---

# Requirements

You may use only Python standard library and Flask.

Focus on:

* Correctness
* Readability
* Simplicity

No database is required.

No authentication is required.

No frontend is required.

---

# Evaluation

Your solution will be evaluated using automated tests.

Success criteria:

* Tests pass
* API returns expected JSON
* Expiry calculations are correct
* Domain matching is correct
* Findings are generated correctly
* Code is clear and maintainable

Good luck!
