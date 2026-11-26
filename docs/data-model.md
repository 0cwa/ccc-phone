# Evidence and graph model

The central record is a claim with a subject, predicate and object, qualified by provenance, scope and evidence kind. This prevents a generic capability such as an Android IMS setting from becoming an unsupported assertion about a running Congress network.

## Claim fields

| Field | Meaning |
| --- | --- |
| `id` | Stable identifier within this package |
| `subject`, `predicate`, `object` | The asserted relation; objects may be text, numbers, lists or structured JSON |
| `topic` | Research or technical topic; use `python3 scripts/query_kb.py --list-options` from the repository root for exact values |
| `scope_ids` | Explicit event, service, platform, vendor or recommendation scopes |
| `scope_description` | Additional context, including recipe dates and limitations |
| `evidence_kind` | Nature of the evidence, distinct from truth or deployment confidence |
| `confidence_in_source_reading` | Confidence that the source was understood, not that hardware will work |
| `source_ids` | One or more entries in `sources.json` |
| `retrieved_at` | Date the evidence was collected for this research |
| `runtime_verified_by_this_research` | Always false in this release; there were no live tests |
| `qualification` | Conditions, missing information, or interpretation limits |

Initial source IDs were derived from canonical URLs. Preserve existing IDs and display labels such as `S001` across maintenance edits. `data/source_aliases.json` maps identifiers used during research to the same sources. URL deduplication does not establish that two different URLs have independent evidence: several pages can repeat the same announcement. See [provenance and source identity guidance](provenance.md).

## Evidence kinds

| Kind | Interpretation |
| --- | --- |
| `published_plan` | Announced future configuration; verify actual deployment later |
| `historical_documentation` | Evidence about earlier events or deployments |
| `documented_guidance` | Operator procedure or service description, within its stated scope |
| `operator_policy` | Published support or contribution policy |
| `software_capability` / `code_observation` | Behavior supported or represented by a public software snapshot |
| `vendor_capability` | Product documentation; deployed versions/settings unknown unless independently sourced |
| `protocol_or_platform_fact` | Standard or platform behavior, separate from event configuration |
| `documented_lab_issue` | Specific external experiment or reproducible lab problem |
| `analytical_inference` | Reasoned interpretation of cited evidence |
| `engineering_recommendation` | Proposed next step or test design |
| `source_correction` | A limited correction supported by other primary documentation |
| `source_discrepancy` | Conflicting coverage that remains unresolved |
| `research_gap` | Information not established by the reviewed evidence |

Compatibility seed observations use `community_report_not_tested_by_us`. Their seven feature values reproduce attributed reports, not newly measured outcomes. Missing firmware, hardware revision and individual test dates remain null. A source reporting failure after failed registration may not have tested every later feature independently.

## Scope rules

Event IDs include `35C3` through `40C3`, `Camp2019` and `Camp2023`. They are joined by `EVENTPHONE-general`, `C3GSM-general`, `EPVPN`, `protocol-or-platform`, `vendor-capability`, `software-reference`, `historical-reference`, and `engineering-recommendation`.

Multiple scopes sometimes mean a retrospective discusses several events. They do not prove an identical implementation at each one; read `scope_description` and `qualification`. A claim can target 40C3 while being an engineering recommendation rather than a planned service. Filter scope and evidence kind together.

The source's publication or modification date and its retrieval date are separate. Where known, `source_date_kind` distinguishes publication, last modification, manual build, or talk date. In JSON-LD, `sourceDate` is a string and `sourceDatePrecision` preserves whether it identifies a day, month, or year. Only complete retrieval dates are typed as `xsd:date`. Dates attached to source nodes do not become compatibility-test dates.

## JSON-LD representation

[`data/knowledge_graph.jsonld`](../data/knowledge_graph.jsonld) uses JSON-LD 1.1, RDF reification and PROV source links. It contains the following node classes:

| Class | Contents |
| --- | --- |
| `Entity` | Subject labels used in claims |
| `Scope` | Event and other scope identifiers |
| `Source` / `prov:Entity` | Source URL, provenance metadata and available code hash |
| `Claim` / `rdf:Statement` | Subject, predicate, object, sources, scope and qualifications |
| `CommunityCompatibilityObservation` | Exact reported device details and a structured feature map |
| `SourceConflict` | Competing statements and a qualified resolution |
| `ResearchQuestion` | Missing information and the relevant operator role |

Entity and predicate IRIs use the `urn:ccc-telephony:` namespace. Arrays and structured objects are encoded as JSON-LD `@json` literals. A compatible RDF processor will represent them as RDF JSON literals. This retains the source shape without pretending every text object has already been resolved to a unique real-world entity.

The file is a provenance graph and a seed ontology, not a complete configuration database. In particular, it does not assert unqualified deployed-network triples by materializing each reified claim. That choice is deliberate: consumers must apply event scope, evidence kind and qualifications before deriving an operational view.

## Example SPARQL pattern

After import into a JSON-LD 1.1 capable RDF store, this pattern retrieves only the published cellular plan for 40C3:

```sparql
PREFIX kb: <urn:ccc-telephony:ontology:>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT ?claim ?subjectLabel ?predicate ?object ?url ?qualification
WHERE {
  ?claim a kb:Claim ;
    kb:scope <urn:ccc-telephony:scope:40c3> ;
    kb:evidenceKind "published_plan" ;
    kb:topic "cellular" ;
    rdf:subject ?subject ;
    rdf:predicate ?predicate ;
    rdf:object ?object ;
    prov:wasDerivedFrom ?source ;
    kb:qualification ?qualification .
  ?subject rdfs:label ?subjectLabel .
  ?source kb:url ?url .
}
```

This query is provided as an import example; no external RDF store was provisioned or queried during this research. The bundled Python query tool is independently usable without RDF dependencies.

## Extending the graph with actual tests

Use the field-test schema for new evidence and retain an immutable record of the tested configuration. Treat the record as a new observation linked to its source fixtures. A phone model is not itself a successful test: hardware revision, firmware, SIM generation, connection path, event, feature and security settings can all alter the outcome.

Keep unknown, untested, blocked and not-applicable results distinct from failures. Phone numbers and prefixes are strings. Public test records should use pseudonymous local references for subscriber profiles and sanitized traces, with actual credentials held separately under the team's access rules.

The supplied validator checks structural consistency, not factual truth or full RDF-store interoperability. Revisit the source evidence and repeat a controlled test when making a deployment decision. Follow the [observation workflow](../observations/README.md) before promoting a new field record into curated claims or observations.
