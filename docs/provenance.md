# Provenance and maintenance notes

The initial research was compiled with assistance from ChatGPT on **26 November 2026** for investigating phone interoperability at Chaos Communication Congress. It draws on 102 public primary sources: operator and event documentation, upstream source repositories, standards, manufacturer documentation, and historical event material. The records identify their sources and qualifications individually.

No handset or live network was tested. Community compatibility entries are attributed reports. Video landing pages and descriptions were reviewed where identified; full recordings were not transcribed. Repository code observations identify an available blob hash where recorded and do not establish the deployed revision.

## What was retained

- Canonical source URLs, stable source IDs, human source labels, research aliases, source scope and type.
- Retrieval dates and known source dates, including date kinds such as modification, publication, manual build, and talk date.
- Exact event and evidence scope, confidence in reading the source, qualifications, and runtime-verification flags.
- Reported feature outcomes, missing firmware/hardware values, and unknown individual test dates.
- Conflicting statements and missing deployment information.

Source dates keep their original precision. JSON-LD stores the date string plus `sourceDatePrecision` (`day`, `month`, or `year`), so a source reporting only a year is not encoded as a complete calendar date. Retrieval dates are complete dates and remain separate from observation dates.

Chat-session retrieval identifiers were removed during repository integration. They were not durable source URLs. The original ZIP's file manifest and validation snapshot were also omitted because they describe that export, not future repository edits. Deterministic generation, validation, regression tests, and Git history now provide the maintenance record.

## Source identities and updates

Existing source IDs were derived from canonical URL hashes during the initial research. Preserve them and their human labels. Do not renumber all sources when inserting another source. Add a new unique ID and label and update `data/source_aliases.json` deliberately.

When a page moves without changing its identity, document the URL change while retaining the source's stable ID. When a different document or version provides materially different evidence, add a new source and retain the relationship to the earlier one. A mutable page's new retrieval does not prove that an old handset result was retested.

The package's `as_of` date identifies the evidence snapshot. Updating documentation formatting alone does not justify advancing it. When refreshing the research, review the affected claims and scope/date context, update the relevant source retrieval dates, and align snapshot dates across canonical datasets. Keep historical event claims historical.

## Rights and scope

Linked source documents, repositories, and media retain their original rights and licenses. This repository preserves factual summaries, limited observations, and source links. It does not grant rights in the underlying works or imply endorsement by Eventphone, c3gsm, CCC, or the cited manufacturers.

The local query tool retrieves sourced claims. New field records in `observations/` require review and deliberate promotion into sourced claims or curated observations; merely adding a record does not create a blanket model certification or automatically publish it into the graph. See the [observation workflow](../observations/README.md).
