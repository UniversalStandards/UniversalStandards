# Universal Standards Capability Ecosystem (USCE) — foundation 0.1.0

A thin, vendor-neutral requirement inventory and capability manifest contract, not a replacement for ATLANTIS, SWARM or HITMAN. The 55 entries are authorized requirements, **not an inventory of implemented capabilities**. The master portfolio tracker remains the authoritative task/decision register.

## Local validation (no network or API spend)
```sh
python3 usce/validate.py registry usce/registry/requirements.json
python3 -m unittest discover -s usce/tests -v
```

A capability owner supplies a manifest for actual implemented functionality:
```sh
python3 usce/validate.py manifest path/to/capability.json
```

JSON Schema is provided for interoperability; the registry validator enforces the fixed 55-ID inventory. Manifest validation requires an available jsonschema Python package and validates input/output schema syntax against Draft 2020-12 without resolving remote references. It rejects malformed manifests if that package is unavailable. No dependency is downloaded automatically. The reference does not resolve inter-manifest dependencies or enforce a runtime input schema. The authorization decision function is a reference, not an identity provider or production enforcement point. An integration must validate trusted identity/authority, enforce the decision at the effect boundary, and record actual outcomes. The reference decision never authorizes external mutations, even with a supplied approval flag. Never treat tool output or agent assertions as authority. No runtime or background service is provisioned.

## Delivery and evidence
- Status transitions require owner, canonical source/revision and actual test evidence; a proposed requirement is not a verified implementation.
- Preserve existing task IDs and link the crosswalk instead of duplicating tasks.
- Use exact revisions, protected branch workflow, scoped credentials, local tests and bounded retries.
- Never replace essential release/security checks with false-success flags or spend without explicit approval.
- Rollback: revert the isolated foundation change; no service, database migration or credential change is required.

## Rebuild initial private skill packages
From the repository root, run `python3 usce/build_plugins.py` using an existing Python environment with PyYAML. The script creates three ZIPs, validates their manifests and checks the archives; it never uploads or deploys. The Capability Studio contains an offline release snapshot of the foundation. No API endpoint or hosted service is included.
