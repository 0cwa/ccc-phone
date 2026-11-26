# Recording handset compatibility tests

This is a recommended protocol and an empty record format. It does not report completed hardware tests, establish service availability, or authorize changes to devices or event infrastructure. Coordinate experiments with the device owner and the relevant network operator.

## Why the record is feature-specific

A useful compatibility result identifies the exact device variant, hardware revision, software stack, SIM profile generation, event deployment, access path and conditions. Registration, incoming calls, outgoing calls, audio, messaging and mobility can have different outcomes. Record each result separately instead of assigning a global compatible/incompatible label to a model or brand.

The template contains 40 feature outcomes, initially `not_tested`. It also separates a native cellular voice service from an ordinary SIP application using cellular data. Advertised product capabilities and published event plans are source evidence; they do not count as a successful field test.

## Files and unknown values

Copy [`templates/field_test_record.template.json`](../templates/field_test_record.template.json) for each distinct device/deployment/configuration combination. Set `metadata.record_kind` to `test_record` and assign a non-identifying local record ID. Keep the original template empty. Validate the completed record against [`schemas/field_test_record.schema.json`](../schemas/field_test_record.schema.json). See the [observation workflow](../observations/README.md) for repository ingestion.

Use `null` for an unknown or unrecorded scalar, and `unknown` where an enumerated field provides that value. An empty array means no entries have been recorded; it does not mean the device lacks a capability. Never substitute zero, an empty string or a guessed value for missing information.

| Outcome | Meaning |
| --- | --- |
| `not_tested` | No test of this feature was performed. |
| `passed` | The expected behavior was observed under the recorded conditions. |
| `failed` | The agreed test was performed and the expected behavior was not achieved. |
| `partial` | Only part of the expected behavior worked; explain which part. |
| `blocked` | A prerequisite, service or permission prevented the test; explain the blocker. |
| `not_applicable` | This feature does not apply to this device/path or the agreed test scope; explain why. |
| `unknown` | The available evidence does not establish an outcome; explain the uncertainty. |

A completed record can contain untested features. `metadata.record_state = completed` means the planned recording work is complete, not that every service passed.

## Ten-step operator-coordinated protocol

1. **Agree the target and scope.** Identify the event and deployment, ask the operator which services are currently available, and agree the test window and endpoints. Preserve planned, operator-confirmed and observed status separately. Use designated test endpoints rather than emergency or unrelated subscriber numbers.

2. **Record the exact baseline.** Capture SKU/model code, region, hardware revision, firmware, OS build, baseband, app version/build and carrier configuration where available. Record only a non-identifying SIM generation/profile reference. Attach relevant source IDs from `sources.json` and distinguish vendor documentation from observations.

3. **Choose controls and evidence.** Identify a known-good control endpoint and, where useful, a control phone or SIM profile. Agree which device-owned or operator-provided logs can be collected. Decide how evidence will be sanitized and referenced before collecting it.

4. **Describe the complete connection path.** Record direct DECT, SIP, native cellular, analog, ISDN or an adapter/gateway chain. Include the data bearer where relevant. A DECT handset connected through its own SIP base is a different test from a handset subscribed directly to event DECT.

5. **Test discovery and registration in stages.** Verify the intended radio or transport connection, then device/network registration, then any extension activation. Record actual RAT, band, PLMN, transport, controller/server version and settings when known. Do not infer these from a product family name or copy them from a different year's event.

6. **Verify provisioning and packet data where applicable.** Use the operator's current activation procedure and data profile. Record SIM read, authentication, packet-session establishment, DNS and data transfer independently. Store a profile reference rather than credentials or activation tokens. Stop at the failed prerequisite and identify dependent features as blocked if they cannot be tested meaningfully.

7. **Test calls and media in both directions.** Use the agreed internal endpoints first. Record outgoing/incoming setup, intelligible audio in both directions, negotiated codec, DTMF, identity display and applicable supplementary features. Test external calling only when the extension class and agreed scope permit it. Record security settings and observed negotiation separately from advertised support.

8. **Test cellular voice and messaging explicitly.** Where applicable, record native incoming/outgoing voice, SMS in each direction, IMS registration, VoLTE, VoNR and agreed fallback scenarios separately. A data session or a radio-status icon is insufficient evidence that a native voice service worked. Confirm the actual bearer or operator evidence used to establish the result.

9. **Test persistence and movement.** Record the idle interval, controlled reboot, coverage/cell transition and any network roaming test. Check incoming reachability after each applicable transition and record call continuity separately from later re-registration. Keep mobility routes and site details at an appropriate, non-sensitive level.

10. **Isolate variables and publish qualified findings.** Compare the phone and SIM/profile against controls one variable at a time. Before trying a configuration change, agree the exact change and restoration with the owner/operator. Repeat relevant tests, restore the agreed baseline, and attach sanitized evidence. Leave remaining hypotheses as proposed next steps; do not turn a proposed fix into a demonstrated result.

## Evidence and ingestion

Use opaque references for test accounts, extensions, devices and SIM profiles. Do not include IMSI, ICCID, IMEI, serial numbers, MAC addresses, subscriber keys, ADM/PIN/PUK values, passwords, eSIM activation codes or unrelated users' traffic. Public network identifiers such as MCC/MNC belong in the network fields, not in a subscriber identity field.

Every `passed`, `failed` or `partial` result requires an observation time, repetition count, observed behavior and at least one evidence reference. A sanitized written observation can be evidence; raw packet captures are not required. Redact an artifact before hashing it and store the SHA-256 of the exact sanitized bytes. A hash identifies the artifact; it does not prove that the artifact is accurate or appropriately sanitized.

The schema prevents arbitrary extra fields and rejects measured outcomes inside the template. It cannot detect all private data hidden in free text, resolve evidence references, enforce timestamp ordering or establish that a test occurred. Before ingestion, review sanitization, ensure each evidence ID is unique and each reference resolves, check timing, and confirm that event and configuration scopes match the claim being created.

Minimal validation example, run from the repository root with Python and `jsonschema` available:

```python
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

schema = json.loads(Path("schemas/field_test_record.schema.json").read_text())
record = json.loads(Path("templates/field_test_record.template.json").read_text())
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
```

Replace the record filename with the instantiated record when validating a real test. A validation success confirms the data structure, not handset compatibility.
