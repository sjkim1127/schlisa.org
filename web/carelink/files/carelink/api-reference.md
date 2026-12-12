# CareLink API quick reference

This is a small FHIR-inspired training API, not a complete FHIR implementation.
All paths are relative to the challenge URL.

Sign in with `POST /api/login` and a JSON object containing `username` and
`password`. The response sets a session cookie and returns an `access_token`.
Use that cookie or the header `Authorization: Bearer <access_token>` on subsequent
requests. Sessions last one hour and reset when the service restarts.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/me` | Current portal account and patient reference |
| GET | `/fhir/Patient/{id}` | Patient record |
| GET | `/fhir/DiagnosticReport?patient={id}` | Current patient reports |
| GET | `/fhir/DiagnosticReport/{id}` | Current version of a report |
| GET | `/api/lab/batches/{batch}/manifest` | Export manifest and archive references |
| GET | `/fhir/DiagnosticReport/{id}/_history/{version}` | A specific archived version |

Reports use `subject.reference` to identify their patient. The `meta.versionId`
field identifies a version. Extensions can carry integration metadata, including
the identifier for the lab batch that processed a report.

Only interact with the supplied competition service.
