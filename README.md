# CCC phone

From ChatGPT: a source-linked knowledge base and local tools for understanding Chaos Communication Congress telephony and helping additional phone models connect.

**Initial research snapshot: 26 November 2026.** The dataset contains 102 primary sources, 192 attributed claims, eight representative community handset reports, nine conflict records, and twelve open questions. The JSON-LD export has 492 nodes. No handset or live network was tested for this initial research.

The snapshot treats **40C3 as a published future plan**, **39C3 as the latest completed Congress baseline**, and **EPVPN as a separate permanent service**. Those are dated research statements. Refresh event information before using it operationally.

## Start here

| Goal | Entry point |
| --- | --- |
| Understand the systems and practical interoperability leads | [Research report](docs/research.md) |
| Use the evidence responsibly in an agent | [Agent guide](docs/agent-guide.md) and [repository instructions](AGENTS.md) |
| Import the evidence into a graph or retrieval system | [JSON-LD graph](data/knowledge_graph.jsonld), [JSONL claims](data/claims.jsonl), and [source catalog](data/sources.json) |
| Understand the schema, scopes, and provenance | [Data model](docs/data-model.md) |
| Test a particular handset | [Testing guide](docs/testing.md), [empty record](templates/field_test_record.template.json), and [schema](schemas/field_test_record.schema.json) |
| Find the unresolved operator questions | [Open questions](data/open_questions.json) |
| Add evidence or improve the tools | [Contributing](CONTRIBUTING.md) |

The report covers Eventphone/POC, GURU3, Yate/YWSD, Mitel DECT, SIP clients and gateways, c3gsm, cellular/IMS, EPDDI, EPVPN, directories, and legacy analog/ISDN. It distinguishes source statements, historical configurations, software capabilities, engineering proposals, and observed compatibility reports.

## Quick start

Use Python 3.10 or newer. Querying and rebuilding use the standard library; full validation and tests also use the declared `jsonschema` dependency.

```sh
git clone https://github.com/0cwa/ccc-phone.git
cd ccc-phone
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt

python3 scripts/query_kb.py --scope 40C3 --topic cellular --kind published_plan
python3 scripts/query_kb.py --scope 40C3 --include-generic --text DECT
python3 scripts/query_kb.py --scope EPVPN --text RTP
python3 scripts/query_kb.py --list-options
```

The query tool requires an explicit `--scope` or `--all-scopes`. `--include-generic` adds generic evidence while retaining its actual scope; it never certifies that configuration for the selected event. Use `--json` for machine-readable results and `--limit 0` for every match. Scripts locate their data relative to the repository, so they also work when called from another directory.

## Maintain the knowledge base

Edit the canonical files, then rebuild and validate:

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 scripts/validate_kb.py --require-schema
python3 -m unittest discover -s tests -v
```

`--check` compares generated output with the canonical inputs without changing files. The checks cover reference integrity, scope and qualification preservation, export parity, source-date precision, field-test records, and query isolation. GitHub Actions runs the same checks on pushes and pull requests. These are data/tool checks, not handset or live-network tests.

Open `docs/research.html` locally for the standalone formatted report and source catalog. GitHub renders the Markdown version directly.

## Repository layout

| Directory | Contents |
| --- | --- |
| `data/` | Canonical sources, claims, community observations, conflicts, questions, and source aliases; generated JSONL, JSON-LD, and statistics |
| `docs/` | Research narrative, agent guidance, data model, testing guide, and generated HTML report |
| `scripts/` | Deterministic build, local query, validation, and report-rendering code |
| `schemas/` | JSON Schema for field-test records |
| `templates/` | Empty starting test record with 40 untested feature outcomes |
| `observations/` | Location and ingestion instructions for future reviewed, sanitized field records |
| `tests/` | Regression checks for scope isolation and evidence integrity |

The canonical JSON files are `sources.json`, `claims.json`, `compatibility_seed.json`, `conflicts.json`, `open_questions.json`, and `source_aliases.json` in `data/`. `docs/research.md` is the canonical report. The builder regenerates `data/claims.jsonl`, `data/knowledge_graph.jsonld`, `data/build_stats.json`, and `docs/research.html`. Generated exports are checked in for immediate use.

Keep exact event, device revision, firmware, SIM generation, connection path, feature, and settings with compatibility evidence. Preserve unknown outcomes and source limitations. Public source URLs and available code hashes provide portable provenance; chat-session retrieval identifiers have been removed.

## Evidence and attribution

The initial package is public-source research assisted by ChatGPT. Each factual record links to its supporting source. Original documentation, code, and media remain governed by their own rights and licenses; the repository contains attributed research summaries and links, not full copies of those works. See [provenance notes](docs/provenance.md).

No installable agent skill, deployment, live registration, or operator outreach is performed by the local tools. Their purpose is to help people and agents inspect evidence and prepare reproducible work.
