# Agent instructions

## Purpose and scope

Maintain a sourced knowledge base about Chaos Communication Congress telephony and the evidence needed to connect additional phone models. Treat it as research and interoperability documentation. An editing or research request does not authorize testing a live network, changing a handset or network configuration, contacting operators, or posting to external services. Follow authorization already given in the conversation and do not repeatedly ask for permission for the same authorized work.

Read `README.md`, the relevant documentation in `docs/`, and the existing record format before changing data. Work only on the requested scope and preserve unrelated changes.

## Canonical files and generated files

The canonical structured records are:

- `data/sources.json`
- `data/claims.json`
- `data/compatibility_seed.json`
- `data/conflicts.json`
- `data/open_questions.json`
- `data/source_aliases.json`

The canonical human report is `docs/research.md`. Supporting guidance is in `docs/agent-guide.md`, `docs/data-model.md`, and `docs/testing.md`. The field-test contract is `schemas/field_test_record.schema.json`; its empty starting record is `templates/field_test_record.template.json`.

`scripts/build.py` generates `data/claims.jsonl`, `data/knowledge_graph.jsonld`, `data/build_stats.json`, and `docs/research.html`. Edit the canonical inputs and regenerate these outputs. Do not repair generated files by hand or add claims solely to an export. Preserve stable source and claim identifiers; maintain source aliases rather than silently replacing identities.

## Evidence rules

Every new factual technical claim needs a relevant primary source and a valid `source_ids` reference. Prefer the event operator, event organizer, upstream project, standards body, or manufacturer. Record a stable URL, retrieval date, and publication or modification date when the source provides one. Leave unknown dates unknown and preserve their precision: a month or year alone must not become an invented day.

Preserve event scope, software or hardware version, evidence kind, qualifications, and any runtime-verification flag. A published plan is not a deployment observation. A historical deployment is not the current event. A software capability or vendor specification is not proof that the event enabled it or that a particular handset passed a test. Search snippets and cached pages can differ from the current source; inspect the relevant content before adding a claim.

Separate direct source statements, engineering recommendations, observed test results, and research gaps. Do not fill gaps by guessing. Preserve conflicting evidence in `data/conflicts.json` with the source references and the limits of any proposed resolution. An omission from one source does not automatically disprove another source.

Compatibility claims must identify the exact model/SKU and regional variant, relevant hardware and firmware, OS/baseband or app version, SIM/profile generation where applicable, event/deployment, access path, and tested feature. Registration, incoming and outgoing calls, audio, DTMF, messaging, idle reachability, roaming, and handover have separate outcomes. Keep untested features `not_tested`; distinguish missing prerequisites from demonstrated failures.

## Safe research and test records

Use public documentation and local validation for routine work. Follow `docs/testing.md` for proposed experiments and record them through the field-test schema. Coordinate any actual experiment with the device owner and relevant operator within the user's authorization. Do not automatically send messages, place calls, register devices, transmit radio traffic, scan services, or change network state.

Do not commit credentials, subscriber keys, SIM administrative codes, eSIM activation codes, private subscriber or device identifiers, or unrelated traffic. Use opaque profile/account references and sanitized evidence. Hash the sanitized artifact, not the sensitive original. Free text still requires review even when a record passes schema validation.

## Build and validation

After changing canonical content, regenerate outputs with:

```sh
python3 scripts/build.py
```

Run the repository's required checks before reporting the change as ready:

```sh
python3 scripts/build.py --check
python3 scripts/validate_kb.py --require-schema
python3 -m unittest discover -s tests -v
```

Use `python3 scripts/query_kb.py --help` to inspect the local query interface. Keep default builds, validation, and tests independent of live event services. Fix substantive validation failures; do not weaken a schema or remove a check merely to accept unsupported data. Report what was checked and any remaining failure accurately. These checks validate the knowledge base, not handset interoperability.

## GitHub communication and commits

Do not speak as the user. Any assistant-authored GitHub issue, pull-request body, review, or comment must begin with `From ChatGPT:`. Write warmly and concisely in plain language, explaining the practical benefit when relevant. Pull-request titles should describe the change normally, without a ChatGPT prefix.

Include this trailer in assistant-assisted commits:

```text
Assisted by: ChatGPT
```

Use that attribution rather than a generated-by label. Preserve the repository's private visibility and sharing settings unless the user requests a change. A research or file-editing request alone does not authorize outreach or unrelated GitHub posts.
