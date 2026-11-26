#!/usr/bin/env python3
"""Rebuild portable exports from canonical records, without network access.

Run with --check to detect stale generated files without changing them.
Assisted by: ChatGPT.
"""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

from render_report import render_report

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-") or "unnamed"


def date_precision(value):
    """Preserve a source's actual precision; never invent a month or day."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        date.fromisoformat(value)
        return "day"
    if re.fullmatch(r"\d{4}-\d{2}", value):
        date.fromisoformat(value + "-01")
        return "month"
    if re.fullmatch(r"\d{4}", value):
        date.fromisoformat(value + "-01-01")
        return "year"
    raise ValueError("Unsupported source date: " + repr(value))


def graph_export(claims, sources, observations, conflicts, gaps, as_of):
    ASOF = as_of
    entities = {}
    for c in claims:
        eid = 'urn:ccc-telephony:entity:'+slug(c['subject'])
        if eid in entities and entities[eid]['label'] != c['subject']:
            raise ValueError('Entity IRI collision: '+c['subject'])
        entities.setdefault(eid,{'@id':eid,'@type':'Entity','label':c['subject']})

    context = {
        '@version':1.1,
        '@vocab':'urn:ccc-telephony:ontology:',
        'rdf':'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
        'rdfs':'http://www.w3.org/2000/01/rdf-schema#',
        'prov':'http://www.w3.org/ns/prov#',
        'xsd':'http://www.w3.org/2001/XMLSchema#',
        'label':'rdfs:label',
        'subject':{'@id':'rdf:subject','@type':'@id'},
        'predicate':{'@id':'rdf:predicate','@type':'@id'},
        'object':'rdf:object',
        'sources':{'@id':'prov:wasDerivedFrom','@type':'@id','@container':'@set'},
        'scope':{'@id':'urn:ccc-telephony:ontology:scope','@type':'@id','@container':'@set'},
        'retrievedAt':{'@id':'urn:ccc-telephony:ontology:retrievedAt','@type':'xsd:date'},
        'sourceDate':'urn:ccc-telephony:ontology:sourceDate',
        'url':{'@id':'urn:ccc-telephony:ontology:url','@type':'@id'},
    }
    nodes = list(entities.values())
    for scope in sorted(set(s for c in claims for s in c['scope_ids'])):
        nodes.append({'@id':'urn:ccc-telephony:scope:'+slug(scope),'@type':'Scope','label':scope})
    for s in sources:
        nodes.append({'@id':'urn:ccc-telephony:'+s['id'],'@type':['Source','prov:Entity'],
                      'label':s['title'],'url':s['url'],'sourceType':s['source_type'],
                      'sourceScope':s['scope'],'retrievedAt':s['retrieved_at'],
                      'sourceLabel':s['label'],'accessMethod':s['access_method'],
                      **({'sourceDate':s['source_date'],'sourceDatePrecision':date_precision(s['source_date'])} if s['source_date'] else {}),
                      **({'sourceDateKind':s['source_date_kind']} if s.get('source_date_kind') else {}),
                      **({'contentReviewed':s['content_reviewed']} if s.get('content_reviewed') else {}),
                      **({'blobSha':s['blob_sha']} if s.get('blob_sha') else {})})
    for c in claims:
        value = c['object']
        if isinstance(value,(dict,list)):
            value = {'@value':value,'@type':'@json'}
        nodes.append({'@id':'urn:ccc-telephony:claim:'+c['id'],'@type':['Claim','rdf:Statement'],
                      'subject':'urn:ccc-telephony:entity:'+slug(c['subject']),
                      'predicate':'urn:ccc-telephony:predicate:'+slug(c['predicate']),
                      'object':value,'sources':['urn:ccc-telephony:'+x for x in c['source_ids']],
                      'scope':['urn:ccc-telephony:scope:'+slug(x) for x in c['scope_ids']],
                      'scopeDescription':c['scope_description'],
                      'evidenceKind':c['evidence_kind'],'topic':c['topic'],
                      'confidenceInSourceReading':c['confidence_in_source_reading'],
                      'qualification':c['qualification'],'retrievedAt':c['retrieved_at'],
                      'runtimeVerified':c['runtime_verified_by_this_research']})
    for o in observations:
        features = {k:o[k] for k in ['registration','inbound','outbound','name','number','encryption','phonebook']}
        nodes.append({'@id':'urn:ccc-telephony:observation:'+o['id'],
                      '@type':'CommunityCompatibilityObservation',
                      'label':o['vendor']+' '+o['model'],
                      'vendor':o['vendor'],'model':o['model'],
                      'deviceConfiguration':{'@value':{k:o[k] for k in ['firmware','hardware_revision']},'@type':'@json'},
                      'reportedFeatures':{'@value':features,'@type':'@json'},
                      'sources':['urn:ccc-telephony:'+x for x in o['source_ids']],
                      'evidenceKind':'community_report','scopeDescription':o['event_scope'],
                      'qualification':((o.get('caveat') or '')+' '+o['interpretation']).strip(),
                      'testDateKnown':o['test_date'] is not None,
                      'runtimeVerified':o['measured_by_this_research'],'retrievedAt':o['retrieved_at'],
                      **({'testDate':o['test_date']} if o.get('test_date') else {})})
    for c in conflicts:
        nodes.append({'@id':'urn:ccc-telephony:'+c['id'],'@type':'SourceConflict',
                      'label':c['topic'],'sources':['urn:ccc-telephony:'+x for x in c['source_ids']],
                      'resolution':c['resolution'],
                      'statements':{'@value':{k:v for k,v in c.items() if k not in ['id','topic','source_ids','resolution']},'@type':'@json'},
                      'retrievedAt':ASOF})
    for q in gaps:
        nodes.append({'@id':'urn:ccc-telephony:'+q['id'],'@type':'ResearchQuestion',
                      'label':q['question'],'ownerRole':q['owner_role'],
                      'sources':['urn:ccc-telephony:'+x for x in q['source_ids']],
                      'evidenceKind':'research_gap','retrievedAt':ASOF})
    stats = {
        "sources": len(sources), "claims": len(claims), "entities": len(entities),
        "graph_nodes": len(nodes), "curated_compatibility_reports": len(observations),
        "conflicts": len(conflicts), "open_questions": len(gaps), "as_of": as_of,
    }
    return {"@context": context, "@graph": nodes}, stats


def expected_outputs(root):
    data = root / "data"
    claims_doc = load(data / "claims.json")
    sources_doc = load(data / "sources.json")
    observations_doc = load(data / "compatibility_seed.json")
    conflicts_doc = load(data / "conflicts.json")
    questions_doc = load(data / "open_questions.json")
    as_of = claims_doc["as_of"]
    date.fromisoformat(as_of)
    for document in [sources_doc, observations_doc, conflicts_doc, questions_doc]:
        if document["as_of"] != as_of:
            raise ValueError("Canonical dataset snapshot dates differ")
    graph, stats = graph_export(
        claims_doc["claims"], sources_doc["sources"], observations_doc["observations"],
        conflicts_doc["conflicts"], questions_doc["questions"], as_of,
    )
    return {
        Path("data/claims.jsonl"): "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in claims_doc["claims"]),
        Path("data/knowledge_graph.jsonld"): json_text(graph),
        Path("data/build_stats.json"): json_text(stats),
        Path("docs/research.html"): render_report(root, stats),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without changing them.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (default: parent of scripts/).")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        outputs = expected_outputs(root)
        stale = []
        for relative, content in outputs.items():
            path = root / relative
            expected = content.encode("utf-8")
            if path.is_file() and path.read_bytes() == expected:
                continue
            stale.append(relative)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Build failed: " + str(error), file=sys.stderr)
        return 2
    if args.check and stale:
        print("Generated files are missing or stale:", file=sys.stderr)
        for path in stale:
            print("  " + str(path), file=sys.stderr)
        print("Run python3 scripts/build.py and review the changes.", file=sys.stderr)
        return 1
    if args.check:
        print("All four generated exports match the canonical inputs.")
    else:
        print("Generated " + str(len(outputs)) + " exports; updated " + str(len(stale)) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
