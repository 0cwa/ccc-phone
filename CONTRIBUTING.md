# Contributing

Contributions should help a future reader or agent determine what is known about an event's telephony network, what remains uncertain, and what evidence would establish support for a particular phone. A useful contribution may add a source, correct a narrowly scoped claim, document a reproducible test, or explain a conflict between sources.

## Choose the right place to make a change

| Content | Canonical location |
| --- | --- |
| Source URLs, identity, dates, and provenance | `data/sources.json` |
| Individual sourced assertions | `data/claims.json` |
| Imported compatibility evidence and its qualifications | `data/compatibility_seed.json` |
| Conflicting statements and their scoped interpretation | `data/conflicts.json` |
| Questions that the available evidence does not resolve | `data/open_questions.json` |
| Older or alternative source identifiers | `data/source_aliases.json` |
| Human-readable research report | `docs/research.md` |
| Agent guidance and data conventions | `docs/agent-guide.md` and `docs/data-model.md` |
| Proposed testing protocol | `docs/testing.md` |
| Field-test schema and empty record | `schemas/field_test_record.schema.json` and `templates/field_test_record.template.json` |

Read nearby records and `docs/data-model.md` before adding data. Retain existing source and claim IDs when correcting their content. Use the alias map when reconciling source identifiers, and update all affected references deliberately.

The JSONL export, JSON-LD graph, build statistics, and HTML report are generated. Update the canonical inputs, then run `scripts/build.py`; do not edit those outputs independently.

## Add evidence that can be checked

Use primary sources for technical claims: operator or event documentation, upstream project documentation or code, standards, manufacturer specifications, or an appropriately documented observation. Link the specific page, document section, release, or code revision that supports the assertion. A homepage or a search result is not sufficient when it does not contain the relevant information.

Record when you retrieved the source and preserve any publication or modification date it provides. Keep the original date precision; a source that gives only a month or year does not establish a particular day. Retrieval time and the time a claim applies are different. A current retrieval of an old Congress page does not make its configuration current. Use stable URLs and source IDs rather than relying on citations that exist only inside a chat session.

Keep each claim narrow enough to assess. Retain the event, version, service, conditions, evidence status, and limitations. In particular:

- Keep planned services separate from services observed in operation.
- Keep each Congress or Camp deployment separate from other events.
- Keep generic software or device capabilities separate from the event's actual configuration.
- Keep operator statements, reported compatibility, direct test observations, and engineering recommendations distinguishable.
- Preserve an unknown value instead of guessing it, and preserve a real disagreement instead of silently choosing a convenient source.

If a new source changes the interpretation of an older one, explain the relationship in `data/conflicts.json` and adjust the affected claims. A later page can supersede an earlier statement, but confirm the dates and scope before treating it that way. Where the evidence remains incomplete, add an open question.

## Contribute a handset test

Start from `templates/field_test_record.template.json` and follow `docs/testing.md`. The template is deliberately empty and its outcomes are `not_tested`; copying it does not create test evidence. Identify the exact SKU and region, hardware revision, firmware, OS/baseband or application version, relevant SIM/profile generation, event deployment, access path, and configuration.

Report individual features. A phone may register successfully and still fail an incoming call, DTMF, a codec negotiation, idle reachability, messaging, or handover. A SIP application using cellular data and native cellular voice are different access paths. Do not turn one successful feature into a blanket model-compatibility claim.

Document the expected and observed behavior, repetitions, timing, control device or endpoint, and sanitized evidence. If the network service was unavailable or another prerequisite was missing, record that limitation rather than concluding that the phone is incompatible. A proposed workaround belongs in recommendations until it has been tested under stated conditions.

Research and repository contributions do not automatically authorize live tests, operator outreach, phone calls, device registration, radio transmission, scanning, or configuration changes. Agree the experiment and scope with the device owner and the relevant operator before conducting it. Follow the authorization already given for the task.

## Keep sensitive data out of contributions

Use non-identifying references for accounts, endpoints, devices, and SIM profiles. Do not submit subscriber keys, passwords, SIM administrative codes, eSIM activation codes, full subscriber/device identifiers, or traffic belonging to other people. Redact evidence before adding it and before computing an artifact hash. Review free-text fields as well as structured fields; schema validation cannot detect every secret.

## Build and validate

Use the Python environment and dependencies described in the repository's setup instructions. Regenerate derived files after changing canonical content:

```sh
python3 scripts/build.py
```

Then run:

```sh
python3 scripts/build.py --check
python3 scripts/validate_kb.py --require-schema
python3 -m unittest discover -s tests -v
```

The build check detects stale generated output. The validator checks the repository's data and schema requirements. The unit tests check the implemented tooling behavior. None of these checks proves that a handset works on the live network. Use `python3 scripts/query_kb.py --help` to inspect the supported local queries when reviewing your changes.

Keep validation and tests offline and reproducible. Add or update tests when a tooling change introduces a meaningful behavior or regression risk. Fix the underlying issue rather than weakening validation to make an unsupported record pass.

## Describe the change clearly

Explain the concrete correction or addition, the evidence supporting it, its event/version scope, and how it helps readers. Include the validation performed and any remaining uncertainty. Avoid claiming broader coverage than the evidence supports.

For assistant-authored GitHub issues, pull-request bodies, reviews, and comments, begin with `From ChatGPT:` and do not impersonate the user. Use a normal descriptive pull-request title. Keep the body warm, concise, and clear, with the practical benefit stated when relevant.

Assistant-assisted commits must include:

```text
Assisted by: ChatGPT
```

Preserve the repository's private visibility and existing sharing settings unless the user requests otherwise. Do not treat preparing a contribution as authorization for unrelated messages or posts.
