# CareLink

Category: Healthcare / Web API security · Difficulty: Medium · Suggested points: 350

CareLink is a fictional clinic's patient portal. A migration removed a quality-
assurance canary from a current diagnostic report, but an earlier version may
still exist in the archive. Your account belongs to a different synthetic patient.

Recover the canary from that archived report and submit it as `LISATHON{...}`.

Open the challenge URL supplied by the organizers and sign in:

```
Username: alex.demo
Password: PatientDemo!2026
```

The portal exposes a small FHIR-inspired API. An API reference is available at
`/api/docs`, with an offline copy in `api-reference.md`. Inspect your own records,
follow the references, and compare how the API handles current and older resources.
Brute force and external services are unnecessary. All data is fictional.
