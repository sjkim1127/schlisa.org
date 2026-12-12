INCIDENT 2026-02-11 02:14 — vehicle self-unlocked in a parked lot.

Captured: candump.log from the vehicle's CAN gateway (OBD-II tap).
Also recovered: partial.dbc, E2E_profile.txt, ISO-TP_notes.txt.

Questions:
  1. Which unlock frame is not from the BCM? (counter/CRC analysis)
  2. What did the diagnostic session do?
  3. Recover the incident record from the UDS ReadDataByIdentifier
     response (DID 0xF190).

Note: the gateway reported an rx overrun during the session; some
tester frames are missing from the capture.
