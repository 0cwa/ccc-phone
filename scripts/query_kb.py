#!/usr/bin/env python3
"""Query the sourced claims without silently borrowing another event's facts.

Uses only the Python standard library. Run --list-options to discover exact
scope, topic and evidence-kind values. Output includes source URLs and caveats.
The default data directory is ../data relative to this script, independent of
the working directory. --directory remains an alias for --data-dir.
"""

import argparse
import json
from pathlib import Path
import sys


GENERIC_SCOPES = {
    "EVENTPHONE-general",
    "C3GSM-general",
    "protocol-or-platform",
    "software-reference",
    "vendor-capability",
    "engineering-recommendation",
}
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_data(directory):
    """Read the local export; never fetch credentials or contact a service."""
    with (directory / "claims.json").open(encoding="utf-8") as handle:
        claims_document = json.load(handle)
    with (directory / "sources.json").open(encoding="utf-8") as handle:
        source_document = json.load(handle)
    return claims_document, {
        source["id"]: source for source in source_document["sources"]
    }


def options_for(claims):
    return {
        "scopes": sorted({scope for item in claims for scope in item["scope_ids"]}),
        "topics": sorted({item["topic"] for item in claims}),
        "kinds": sorted({item["evidence_kind"] for item in claims}),
    }


def resolve_values(values, available, label, parser):
    lookup = {value.casefold(): value for value in available}
    resolved = set()
    for value in values or []:
        if value.casefold() not in lookup:
            parser.error(
                f"Unknown {label} {value!r}. Available: {', '.join(available)}"
            )
        resolved.add(lookup[value.casefold()])
    return resolved


def printable(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python3 scripts/query_kb.py --scope 40C3 --topic cellular --kind published_plan\n"
            "  python3 scripts/query_kb.py --scope 40C3 --include-generic --text SIP\n"
            "  python3 scripts/query_kb.py --scope EPVPN --text port --json\n"
            "  python3 scripts/query_kb.py --all-scopes --text Linphone --limit 0\n\n"
            "Repeated scope/topic/kind filters use OR within that filter; separate\n"
            "filters and repeated --text terms use AND. Topics are exact labels,\n"
            "so 'sip' and 'sip_core' are distinct. No history is added implicitly."
        ),
    )
    parser.add_argument(
        "--data-dir", "--directory", dest="directory", type=Path,
        default=DEFAULT_DATA_DIR,
        help="Knowledge-base directory (default: ../data relative to the script).",
    )
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--scope", action="append", help="Exact scope; repeat to include others.")
    selection.add_argument(
        "--all-scopes", action="store_true",
        help="Explicitly include every scope, including historical events.",
    )
    parser.add_argument(
        "--include-generic", action="store_true",
        help="With --scope, also include general/operator/platform/software guidance.",
    )
    parser.add_argument("--topic", action="append", help="Exact topic; repeat for OR.")
    parser.add_argument("--kind", action="append", help="Exact evidence kind; repeat for OR.")
    parser.add_argument(
        "--text", action="append", default=[],
        help="Case-insensitive literal substring; repeat to require all terms.",
    )
    parser.add_argument("--limit", type=int, default=20, help="Maximum results; 0 means all (default: 20).")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    parser.add_argument("--list-options", action="store_true", help="List available filter values and exit.")
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be zero or a positive integer")
    if args.include_generic and not args.scope:
        parser.error("--include-generic requires an explicit --scope")
    if not (args.scope or args.all_scopes or args.list_options):
        parser.error("Choose --scope or --all-scopes. An event is never inferred.")
    try:
        document, source_lookup = load_data(args.directory)
        claims = document["claims"]
        options = options_for(claims)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Cannot read this knowledge base: {error}\n")
    if args.list_options:
        options["generic_scopes"] = sorted(GENERIC_SCOPES & set(options["scopes"]))
        if args.json:
            print(json.dumps(options, indent=2, ensure_ascii=False))
        else:
            for name, values in options.items():
                print(f"{name.replace('_', ' ').title()}: {', '.join(values)}")
        return 0
    selected_scopes = resolve_values(args.scope, options["scopes"], "scope", parser)
    selected_topics = resolve_values(args.topic, options["topics"], "topic", parser)
    selected_kinds = resolve_values(args.kind, options["kinds"], "kind", parser)
    included_generic = GENERIC_SCOPES & set(options["scopes"]) if args.include_generic else set()
    matches = []
    for claim in claims:
        scopes = set(claim["scope_ids"])
        requested_match = bool(scopes & selected_scopes)
        generic_match = bool(included_generic) and bool(scopes) and scopes.issubset(included_generic)
        if not args.all_scopes and not (requested_match or generic_match):
            continue
        if selected_topics and claim["topic"] not in selected_topics:
            continue
        if selected_kinds and claim["evidence_kind"] not in selected_kinds:
            continue
        try:
            source_records = [source_lookup[key] for key in claim["source_ids"]]
        except KeyError as error:
            parser.exit(2, f"Claim {claim['id']} has a missing source {error}. Run validate_kb.py.\n")
        searchable = json.dumps(
            {"claim": claim, "sources": source_records}, ensure_ascii=False
        ).casefold()
        if not all(term.casefold() in searchable for term in args.text):
            continue
        record = dict(claim)
        record["sources"] = source_records
        record["selection_reason"] = (
            "all_scopes_explicitly_requested" if args.all_scopes else
            "requested_scope" if requested_match else
            "generic_evidence_explicitly_included"
        )
        matches.append(record)
    visible = matches if args.limit == 0 else matches[:args.limit]
    result = {
        "as_of": document.get("as_of"),
        "selection": {
            "all_scopes": args.all_scopes,
            "requested_scopes": sorted(selected_scopes),
            "included_generic_scopes": sorted(included_generic),
            "topics": sorted(selected_topics),
            "kinds": sorted(selected_kinds),
            "text_terms": args.text,
            "historical_fallback": False,
        },
        "matched_count": len(matches),
        "returned_count": len(visible),
        "truncated": len(visible) < len(matches),
        "claims": visible,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    print(f"Knowledge base as of {document.get('as_of', 'unknown date')}")
    scope_label = "all scopes (including historical events)" if args.all_scopes else ", ".join(sorted(selected_scopes))
    print(f"Scope: {scope_label}. No implicit historical fallback.")
    if included_generic:
        print("Generic guidance explicitly included; it does not certify the selected event.")
    print(f"Showing {len(visible)} of {len(matches)} matching claims.")
    if not matches:
        print("No matching evidence. This does not prove that a feature is unavailable.")
    for claim in visible:
        print(f"\n[{claim['id']}] {claim['subject']} — {claim['predicate']}: {printable(claim['object'])}")
        print(f"  Scope: {', '.join(claim['scope_ids'])}; {claim['scope_description']}")
        print(f"  Evidence: {claim['evidence_kind']}; topic: {claim['topic']}")
        if claim.get("qualification"):
            print(f"  Qualification: {claim['qualification']}")
        for source in claim["sources"]:
            date = source.get("source_date") or "date not established"
            print(f"  Source: {source.get('label', source['id'])} — {source['title']} ({date})")
            print(f"          {source['url']}")
    if result["truncated"]:
        print("\nResults were limited. Use --limit 0 to display every match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
