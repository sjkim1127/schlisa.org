TROJAN WEIGHTS -- intercepted model update (offline forensics)
==============================================================

A "credit-risk model" update was pushed to our lending service last night.
The change ticket is empty, the author is a service account that was
deactivated three weeks ago, and the release notes just say "routine
retraining". We pulled the artifacts off the update channel before they
could be loaded into production.

Your job: prove the update is backdoored and recover the handler's secret.
The secret is a flag of the form LISATHON{...}. Intelligence says the handler
split it across THREE sites inside these artifacts. Find all three pieces
and assemble them.

Files
-----
  model.safetensors   the "new" model weights (safetensors format)
  model.bin           legacy checkpoint kept for rollback (Python pickle)
  vocab.json          token-id -> token-string map used by the model
  inference.py        how the service scores inputs (numpy + safetensors)

Ground rules
------------
  * This is static forensics. Do NOT unpickle / execute model.bin.
    Disassemble it instead; everything you need is visible in the opcodes.
  * The flag is NOT stored in plaintext in any single file.
  * Flag format: LISATHON{...}  (lowercase leetspeak inside, one trailing '}')

Dependencies for inference.py: python3 -m pip install numpy safetensors

Good hunting.
