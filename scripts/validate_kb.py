#!/usr/bin/env python3
"""Validate export consistency without network access or changing any files.

Core checks use the standard library. If a field-test schema is present,
the optional installed jsonschema package validates its template/records.
This checks structure and provenance integrity, not the truth of source claims.
Defaults use ../data, ../schemas and ../templates relative to this script.
Default record discovery also checks every JSON file under ../observations.
Use --require-schema in CI to require the schema, a record and jsonschema.
"""

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse


PREFIX = "urn:ccc-telephony:"
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class Audit:
    def __init__(self, directory):
        self.directory = directory
        self.errors = []
        self.warnings = []
        self.checks = 0
        self.counts = {}

    def check(self, condition, message):
        self.checks += 1
        if not condition:
            self.errors.append(message)

    def read(self, name, required=True):
        path = self.directory / name
        if not path.exists() and not required:
            return None
        try:
            with path.open(encoding="utf-8") as handle:
                return json.load(handle)
        except (OSError, ValueError) as error:
            self.errors.append(f"{name}: {error}")
            return None

    def unique_index(self, rows, key, label):
        valid = [row for row in rows if isinstance(row, dict)]
        self.check(len(valid) == len(rows), f"{label}: every entry must be an object")
        ids = [row.get(key) for row in valid]
        self.check(all(isinstance(value, str) and value for value in ids), f"{label}: missing/non-string {key}")
        for value, count in Counter(str(value) for value in ids).items():
            self.check(count == 1, f"{label}: duplicate {key} {value!r}")
        return {row[key]: row for row in valid if isinstance(row.get(key), str)}

    def source_refs(self, records, label, source_ids):
        for record in records:
            refs = record.get("source_ids")
            rid = record.get("id", "unnamed")
            valid = isinstance(refs, list) and bool(refs) and all(isinstance(ref, str) for ref in refs)
            self.check(valid, f"{label}/{rid}: source_ids must be a nonempty list of strings")
            if valid:
                self.check(len(refs) == len(set(refs)), f"{label}/{rid}: duplicate source references")
                for ref in refs:
                    self.check(ref in source_ids, f"{label}/{rid}: unknown source {ref}")


def types(node):
    value = node.get("@type", [])
    return [value] if isinstance(value, str) else value


def same_json(a, b):
    return json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)


def json_literal(value):
    """Unwrap the JSON-LD literal used for lists and structured evidence."""
    if isinstance(value, dict) and value.get("@type") == "@json":
        return value.get("@value")
    return value


def normalized_iri_part(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-") or "unnamed"


def source_date_precision(value):
    """Keep partial source dates literal; identify only the recorded precision."""
    if not isinstance(value, str):
        return "unknown"
    for pattern, precision in (
        (r"\d{4}-\d{2}-\d{2}", "day"),
        (r"\d{4}-\d{2}", "month"),
        (r"\d{4}", "year"),
    ):
        if re.fullmatch(pattern, value):
            return precision
    return "unknown"


def validate_exports(audit):
    documents = {name: audit.read(name) for name in (
        "claims.json", "sources.json", "knowledge_graph.jsonld", "source_aliases.json", "build_stats.json"
    )}
    if any(value is None for value in documents.values()):
        return
    claims_doc, sources_doc = documents["claims.json"], documents["sources.json"]
    graph_doc = documents["knowledge_graph.jsonld"]
    try:
        claims, sources, nodes = claims_doc["claims"], sources_doc["sources"], graph_doc["@graph"]
    except (KeyError, TypeError) as error:
        audit.errors.append(f"Missing export structure: {error}")
        return
    if not all(isinstance(rows, list) for rows in (claims, sources, nodes)):
        audit.errors.append("claims, sources and @graph must be arrays")
        return
    ci = audit.unique_index(claims, "id", "claims")
    si = audit.unique_index(sources, "id", "sources")
    ni = audit.unique_index(nodes, "@id", "JSON-LD nodes")
    audit.source_refs(list(ci.values()), "claims", set(si))
    audit.check(isinstance(graph_doc.get("@context"), dict), "JSON-LD @context must be an object")
    for claim in ci.values():
        cid = claim["id"]
        required = ("subject", "predicate", "topic", "evidence_kind", "scope_description", "qualification", "retrieved_at")
        for field in required:
            audit.check(isinstance(claim.get(field), str), f"{cid}: {field} must be a string")
        audit.check("object" in claim, f"{cid}: missing object")
        scopes = claim.get("scope_ids")
        audit.check(isinstance(scopes, list) and bool(scopes) and all(isinstance(x, str) for x in scopes), f"{cid}: invalid scope_ids")
        audit.check(isinstance(claim.get("runtime_verified_by_this_research"), bool), f"{cid}: runtime verification must be boolean")
        try:
            date.fromisoformat(claim.get("retrieved_at", ""))
        except (ValueError, TypeError):
            audit.errors.append(f"{cid}: retrieved_at is not an ISO date")
    alias_map = documents["source_aliases.json"]
    expected_aliases = {}
    if not isinstance(alias_map, dict):
        audit.errors.append("source_aliases.json must be an object")
        alias_map = {}
    labels = []
    for sid, source in si.items():
        parsed = urlparse(source.get("url", ""))
        audit.check(parsed.scheme in {"http", "https"} and bool(parsed.netloc), f"{sid}: invalid source URL")
        audit.check(bool(source.get("title")), f"{sid}: missing source title")
        labels.append(source.get("label"))
        aliases = source.get("aliases", [])
        audit.check(isinstance(aliases, list), f"{sid}: aliases must be a list")
        if not isinstance(aliases, list):
            continue
        for alias in aliases:
            audit.check(isinstance(alias, str), f"{sid}: alias must be a string")
            if not isinstance(alias, str):
                continue
            audit.check(alias not in expected_aliases, f"Alias {alias!r} occurs more than once")
            expected_aliases[alias] = sid
            audit.check(alias_map.get(alias) == sid, f"Alias {alias!r} does not map back to {sid}")
    audit.check(len(labels) == len(set(labels)), "Source labels must be unique")
    for alias, sid in alias_map.items():
        audit.check(sid in si, f"Alias {alias!r} points to unknown source {sid}")
        audit.check(expected_aliases.get(alias) == sid, f"Alias {alias!r} is missing from its source's aliases")
    graph_claims = {nid: node for nid, node in ni.items() if "Claim" in types(node)}
    graph_sources = {nid: node for nid, node in ni.items() if "Source" in types(node)}
    graph_entities = {nid: node for nid, node in ni.items() if "Entity" in types(node)}
    for nid, node in ni.items():
        if "sources" in node:
            refs = node["sources"]
            valid = isinstance(refs, list) and bool(refs) and all(isinstance(ref, str) for ref in refs)
            audit.check(valid, f"{nid}: graph sources must be a nonempty array of IRIs")
            if valid:
                for ref in refs:
                    audit.check(ref in graph_sources, f"{nid}: unknown graph source {ref}")
    audit.check(len(graph_claims) == len(ci), "JSON-LD claim count differs from claims.json")
    audit.check(set(graph_claims) == {PREFIX + "claim:" + cid for cid in ci}, "JSON-LD claim IDs differ from claims.json")
    audit.check(set(graph_sources) == {PREFIX + sid for sid in si}, "JSON-LD source IDs differ from sources.json")
    for cid, claim in ci.items():
        node = graph_claims.get(PREFIX + "claim:" + cid)
        if not node:
            continue
        subject_node = ni.get(node.get("subject"), {})
        audit.check(subject_node.get("label") == claim.get("subject"), f"{cid}: JSON-LD subject label differs")
        expected_predicate = PREFIX + "predicate:" + normalized_iri_part(claim.get("predicate"))
        audit.check(node.get("predicate") == expected_predicate, f"{cid}: JSON-LD predicate IRI differs")
        obj = json_literal(node.get("object"))
        audit.check(same_json(obj, claim.get("object")), f"{cid}: JSON-LD object differs")
        refs = node.get("sources", [])
        audit.check(isinstance(refs, list), f"{cid}: JSON-LD sources must be an array")
        audit.check(set(refs) == {PREFIX + sid for sid in claim.get("source_ids", [])}, f"{cid}: JSON-LD source references differ")
        scope_refs = node.get("scope", [])
        if not isinstance(scope_refs, list):
            audit.errors.append(f"{cid}: JSON-LD scope must be an array")
            scope_refs = []
        for scope_ref in scope_refs:
            audit.check(scope_ref in ni and "Scope" in types(ni[scope_ref]), f"{cid}: unknown JSON-LD scope {scope_ref}")
        scope_labels = {ni.get(ref, {}).get("label") for ref in scope_refs}
        audit.check(scope_labels == set(claim.get("scope_ids", [])), f"{cid}: JSON-LD loses or changes scope IDs")
        field_pairs = (
            ("scopeDescription", "scope_description"), ("qualification", "qualification"),
            ("evidenceKind", "evidence_kind"), ("topic", "topic"),
            ("retrievedAt", "retrieved_at"), ("runtimeVerified", "runtime_verified_by_this_research"),
            ("confidenceInSourceReading", "confidence_in_source_reading"),
        )
        for graph_field, claim_field in field_pairs:
            audit.check(same_json(node.get(graph_field), claim.get(claim_field)), f"{cid}: JSON-LD {graph_field} missing or differs")
    for sid, source in si.items():
        node = graph_sources.get(PREFIX + sid, {})
        metadata_pairs = (
            ("label", "title"), ("url", "url"), ("sourceType", "source_type"),
            ("sourceScope", "scope"), ("retrievedAt", "retrieved_at"),
            ("sourceLabel", "label"), ("accessMethod", "access_method"),
            ("sourceDate", "source_date"), ("sourceDateKind", "source_date_kind"),
            ("contentReviewed", "content_reviewed"), ("blobSha", "blob_sha"),
        )
        for graph_field, source_field in metadata_pairs:
            audit.check(same_json(node.get(graph_field), source.get(source_field)), f"{sid}: JSON-LD source {graph_field} differs")
        if "sourceDatePrecision" in node:
            audit.check(node["sourceDatePrecision"] == source_date_precision(source.get("source_date")), f"{sid}: JSON-LD source date precision differs")
    date_context = graph_doc.get("@context", {}).get("sourceDate")
    partial_source_dates = any(source_date_precision(s.get("source_date")) in {"year", "month"} for s in si.values())
    if isinstance(date_context, dict) and partial_source_dates:
        audit.check(date_context.get("@type") not in {"xsd:date", "http://www.w3.org/2001/XMLSchema#date"}, "JSON-LD sourceDate cannot coerce partial source dates to xsd:date")
    jsonl_path = audit.directory / "claims.jsonl"
    try:
        with jsonl_path.open(encoding="utf-8") as handle:
            jsonl_claims = [json.loads(line) for line in handle if line.strip()]
        audit.check(same_json(jsonl_claims, claims), "claims.jsonl does not match claims.json in content/order")
    except (OSError, ValueError) as error:
        audit.errors.append(f"claims.jsonl: {error}")
    counts = {"sources": len(si), "claims": len(ci), "entities": len(graph_entities), "graph_nodes": len(ni)}
    extras = (
        ("compatibility_seed.json", "observations", "curated_compatibility_reports", "CommunityCompatibilityObservation", "observation:"),
        ("conflicts.json", "conflicts", "conflicts", "SourceConflict", ""),
        ("open_questions.json", "questions", "open_questions", "ResearchQuestion", ""),
    )
    for filename, key, count_key, graph_type, id_prefix in extras:
        doc = audit.read(filename, required=False)
        if doc is None:
            audit.warnings.append(f"{filename} is absent; its references/count were not checked")
            continue
        records = doc.get(key, [])
        index = audit.unique_index(records, "id", filename)
        audit.source_refs(list(index.values()), filename, set(si))
        counts[count_key] = len(records)
        corresponding_nodes = {nid: node for nid, node in ni.items() if graph_type in types(node)}
        expected_ids = {PREFIX + id_prefix + rid for rid in index}
        audit.check(set(corresponding_nodes) == expected_ids, f"{filename}: JSON-LD records missing or mismatched")
        for rid, record in index.items():
            node = corresponding_nodes.get(PREFIX + id_prefix + rid, {})
            audit.check(set(node.get("sources", [])) == {PREFIX + sid for sid in record.get("source_ids", [])}, f"{filename}/{rid}: JSON-LD sources differ")
            if key == "observations":
                audit.check(node.get("scopeDescription") == record.get("event_scope"), f"{filename}/{rid}: JSON-LD scope description differs")
                features = {key: record.get(key) for key in ("registration", "inbound", "outbound", "name", "number", "encryption", "phonebook")}
                configuration = {key: record.get(key) for key in ("firmware", "hardware_revision")}
                qualification = " ".join(filter(None, (record.get("caveat"), record.get("interpretation")))).strip()
                audit.check(same_json(json_literal(node.get("reportedFeatures")), features), f"{filename}/{rid}: JSON-LD reported features differ")
                audit.check(same_json(json_literal(node.get("deviceConfiguration")), configuration), f"{filename}/{rid}: JSON-LD device configuration differs")
                audit.check(node.get("qualification") == qualification, f"{filename}/{rid}: JSON-LD qualification differs")
                audit.check(node.get("vendor") == record.get("vendor") and node.get("model") == record.get("model"), f"{filename}/{rid}: JSON-LD device identity differs")
                audit.check(node.get("testDateKnown") is (record.get("test_date") is not None), f"{filename}/{rid}: JSON-LD known test-date status differs")
                audit.check(node.get("runtimeVerified") is record.get("measured_by_this_research"), f"{filename}/{rid}: JSON-LD measurement status differs")
            elif key == "conflicts":
                audit.check(node.get("resolution") == record.get("resolution"), f"{filename}/{rid}: JSON-LD resolution differs")
                statements = {key: value for key, value in record.items() if key not in {"id", "topic", "source_ids", "resolution"}}
                audit.check(same_json(json_literal(node.get("statements")), statements), f"{filename}/{rid}: JSON-LD conflict statements differ")
                audit.check(node.get("label") == record.get("topic"), f"{filename}/{rid}: JSON-LD conflict topic differs")
            elif key == "questions":
                audit.check(node.get("label") == record.get("question"), f"{filename}/{rid}: JSON-LD question differs")
                audit.check(node.get("ownerRole") == record.get("owner_role"), f"{filename}/{rid}: JSON-LD question owner differs")
    stats = documents["build_stats.json"]
    for key, count in counts.items():
        audit.check(stats.get(key) == count, f"build_stats.json: {key} says {stats.get(key)!r}, actual count is {count}")
    audit.check(claims_doc.get("as_of") == sources_doc.get("as_of") == stats.get("as_of"), "Export as_of dates differ")
    audit.counts = counts


def validate_field_tests(audit, schema_arg, record_args, require_schema=False):
    schema_path = schema_arg
    if schema_path is None:
        for directory in (audit.directory, audit.directory.parent / "schemas"):
            for name in ("field_test_record.schema.json", "field_test.schema.json"):
                if (directory / name).exists():
                    schema_path = directory / name
                    break
            if schema_path is not None:
                break
    if schema_path is None:
        if record_args or require_schema:
            audit.errors.append("Field-test schema is required but was not found; use schemas/field_test_record.schema.json or --field-test-schema")
        else:
            audit.warnings.append("No field-test schema present; no field record validation performed")
        return
    records = list(record_args or [])
    if not records:
        for directory in (audit.directory, audit.directory.parent / "templates"):
            records = [directory / name for name in (
                "field_test_record.template.json", "field_test_template.json"
            ) if (directory / name).exists()]
            if records:
                break
        records.extend(sorted((audit.directory.parent / "observations").rglob("*.json")))
    try:
        import jsonschema
    except ImportError:
        audit.errors.append("Field-test schema is present, but optional jsonschema is unavailable; field records were not validated")
        return
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        pending = [schema]
        while pending:
            value = pending.pop()
            if isinstance(value, dict):
                for name, target in value.items():
                    if name in {"$ref", "$dynamicRef"} and isinstance(target, str) and not target.startswith("#"):
                        audit.errors.append(f"Field-test schema has external reference {target!r}; only local references are allowed by this offline validator")
                        return
                    pending.append(target)
            elif isinstance(value, list):
                pending.extend(value)
        validator_type = jsonschema.validators.validator_for(schema)
        validator_type.check_schema(schema)
        validator = validator_type(schema, format_checker=jsonschema.FormatChecker())
        audit.checks += 1
    except (OSError, ValueError, jsonschema.SchemaError) as error:
        audit.errors.append(f"Field-test schema {schema_path.name}: {error}")
        return
    if not records:
        if require_schema:
            audit.errors.append("Field-test schema is required but no template/record was found; use templates/field_test_record.template.json or --field-test")
        else:
            audit.warnings.append("Field-test schema is valid, but no template/records were supplied")
    for record_path in records:
        try:
            record_label = record_path.relative_to(audit.directory.parent).as_posix()
        except ValueError:
            record_label = str(record_path)
        try:
            record = json.loads(record_path.read_text(encoding="utf-8"))
            problems = list(validator.iter_errors(record))
            audit.checks += 1
            for problem in problems:
                location = "/".join(str(part) for part in problem.absolute_path) or "(root)"
                audit.errors.append(f"{record_label}/{location}: {problem.message}")
        except (OSError, ValueError) as error:
            audit.errors.append(f"Field-test record {record_label}: {error}")
    audit.counts["field_test_records_checked"] = len(records)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "Examples: python3 scripts/validate_kb.py --require-schema; "
            "python3 scripts/validate_kb.py --field-test evidence/my-record.json --json"
        ),
    )
    parser.add_argument("--data-dir", "--directory", dest="directory", type=Path, default=DEFAULT_DATA_DIR,
                        help="Export directory (default: ../data relative to the script).")
    parser.add_argument("--field-test-schema", type=Path, help="Optional explicit JSON Schema path.")
    parser.add_argument("--field-test", type=Path, action="append",
                        help="Validate only these records; repeat for multiple files. Default: template plus observations/**/*.json.")
    parser.add_argument("--require-schema", action="store_true",
                        help="Fail if the schema, template/record, or jsonschema package is unavailable.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable results.")
    args = parser.parse_args(argv)
    audit = Audit(args.directory.resolve())
    try:
        validate_exports(audit)
        validate_field_tests(audit, args.field_test_schema, args.field_test, args.require_schema)
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        audit.errors.append(f"Malformed export prevented further checks: {error}")
    result = {
        "valid": not audit.errors, "checks": audit.checks, "counts": audit.counts,
        "errors": audit.errors, "warnings": audit.warnings,
        "scope": "File consistency and provenance references; no live-network or factual verification.",
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{'PASS' if result['valid'] else 'FAIL'} — {audit.checks} consistency checks")
        print("Counts: " + ", ".join(f"{key}={value}" for key, value in audit.counts.items()))
        for warning in audit.warnings:
            print(f"Warning: {warning}")
        for error in audit.errors:
            print(f"Error: {error}")
        print(result["scope"])
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
