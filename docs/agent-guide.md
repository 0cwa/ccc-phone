# Agent guide to the CCC telephony knowledge base

This guide explains how to retrieve and extend the accompanying research package. It is supporting documentation, not an installed agent skill. The snapshot date is **2026-11-26**; live event conditions require fresh evidence. The diagnostic sequences below are engineering recommendations unless attributed to a documented procedure.

## 1. Read claims together with their provenance

| File | Purpose |
| --- | --- |
| [Claims](../data/claims.json) / [JSONL](../data/claims.jsonl) | Atomic assertions with subject, predicate, object, scope, evidence kind, qualification and source IDs. |
| [Sources](../data/sources.json) | Canonical source IDs, human-readable labels such as S063, URLs, source type, dates and provenance. Repository observations may include a blob hash. |
| [Source aliases](../data/source_aliases.json) | Maps research aliases to canonical source records. |
| [Compatibility seed](../data/compatibility_seed.json) | Eight selected community observations, preserving individual feature results and missing information. |
| [Conflicts](../data/conflicts.json) / [open questions](../data/open_questions.json) | Competing statements, scoped resolutions and questions that public research could not settle. |
| [Knowledge graph](../data/knowledge_graph.jsonld) | Graph representation retaining scope and source relationships. |
| [Research report](research.md) | Narrative context and the engineering backlog. |

Use canonical `source_ids` for joins. References below such as **DC03** or **S007** resolve through the claim and source catalogs. Preserve the whole claim, especially `scope_ids`, `evidence_kind`, `qualification` and `runtime_verified_by_this_research`. High confidence in reading a source is not proof of successful hardware operation. A repository feature establishes software capability, not its deployment at Congress. Null firmware or test dates mean unknown; never replace them with the retrieval date. [R005–R009; DC09; R025]

## 2. Retrieve in this order

1. Establish the target event or service, access path, desired feature, exact device and observed failure stage. Ask only for missing details that would change the diagnosis.
2. Filter claims by that scope and topic. Then retrieve linked sources, compatibility observations, conflicts and open questions. Historical claims can suggest hypotheses, but cannot silently supply current settings.
3. Prefer the current operator's event-specific instructions for provisioning and service policy. Use exact, documented device tests for observed behavior; vendor documents and standards explain capabilities and protocol requirements. Operator-hosted community reports remain reports, even when recently edited.
4. Refresh changeable facts before applying them: event plans, servers, credentials, firmware requirements, radio availability and support procedures. Read a page's publication or modification context; `retrieved_at` records when research accessed it.
5. Answer with the supported conclusion, its event/configuration limits, the first unresolved stage and a small discriminating test. Cite claim IDs or catalog sources.

On this snapshot date, **40C3 is an upcoming event**: its announced services are plans, while 39C3 documentation describes a different event. Published experimental VoLTE/VoNR plans are not successful model tests. [R001–R003; cell-c08; cell-c19]

Resolve apparent contradictions by comparing event, date, extension class and configuration before choosing a winner. Preserve both statements when they describe different scopes. For physical specifications, consult the relevant standard/vendor evidence even if event prose is imprecise: the DECT regional-band conflict has an explicit qualification covering optional ISM variants. Consult `conflicts.json`; do not reduce DC35–DC40 to “all US DECT is 2.4 GHz” or “DECT can never use 2.4 GHz.”

## 3. Keep access paths and identifiers distinct

| Path | Match and retrieve |
| --- | --- |
| Direct EVENTPHONE DECT | Handset regional SKU, GAP support, firmware, radio subscription, claim and per-feature results. [DC03–DC11] |
| SIP client or IP phone | App/firmware, IP connectivity, event-specific account, signaling, media and background reception. [SIP-C009; R010; R015; R018] |
| Native cellular voice | Phone SKU, OS, modem, SIM generation, available RAT/band, extension claim and voice/IMS stages. [R016–R017; cell-c13] |
| Vendor base or ATA with SIP uplink | Both the local handset/base relationship and the gateway's event SIP connection. Success belongs to this path. [R019] |

EPVPN is a separate service. Its working configuration does not certify Congress radios, provisioning or policy; its current documentation excludes EPDDI. EPDDI instead extends an event's DECT coverage through provisioned routers/RFPs. [R020; DC12–DC13]

The documented DECT subscription PIN **`0000`**, the GURU claim token, SIP password, SIM PIN and DECT UAK have different purposes. Do not substitute one for another or store their real private values in public evidence. Numbers and tokens must retain leading zeros. [DC04–DC06; R006–R007; R021]

Match exact hardware and software, including label suffixes and under-battery identifiers. A family label such as “6xx c/d” is not individual certification; an Alcatel 8232 report with one firmware/hardware combination does not establish another revision's result. [DM01–DM04; DC09] For EPDDI, consult the explicit supported-RFP lists: model digits do not identify generations reliably. The documented system constraint is greater than 8.1, not an exact deployed build. The RouterOS 6.x long-term recipe needs confirmation before hardware purchase or downgrade. [DC14–DC19]

## 4. Diagnose the earliest failed stage

| Observation | Next discriminating check | Evidence |
| --- | --- | --- |
| DECT cannot subscribe | Confirm EU regional variant/GAP and target coverage; reproduce subscription near a working RFP. | DC03–DC04, DC08, DC35 |
| DECT subscribes but has a temporary identity | Check correct event extension and successful claim-token call. | DC05–DC06 |
| Calls work but name/encryption/directory fails | Test each feature separately and record display/ciphering settings. | DC09–DC11, DC33 |
| SIP never registers | Check WLAN/IP/DNS, then event account and completed authentication exchange. | SIP-C009, R011, R018 |
| SIP registers but audio fails | Inspect call setup/SDP and media in both directions. | R010, R012 |
| SIP works awake but misses idle calls | Compare app/background permissions, registration/contact state and network reachability before/after sleep. | S007, R015 |
| Cellular data works but native voice fails | Separate IMS registration, incoming/outgoing voice and observed fallback RAT. | R017, cell-c08 |

A compatibility table's failed registration may prevent independent downstream tests. Preserve reported cells and that limitation. Missing models are unknown. Encryption-disabled success must not become an encrypted pass. [DC09–DC11; `compatibility_seed.json`]

## 5. Worked retrieval examples

### A. “Can this new DECT handset join 40C3?”

Retrieve 40C3 access plans **R003**, enrollment **DC03–DC07**, matching observations and the full [S063 compatibility source](https://eventphone.de/doku/dect_phone_compatibility_list). If the exact model is absent, return “no recorded test,” then obtain regional SKU, firmware, hardware revision and GAP evidence. Use **DC35–DC37** to check the radio region rather than the brand name.

With compatible prerequisites and event service available, follow [S064's enrollment procedure](https://eventphone.de/blog/2018/08/30/the-new-dect-registration/): reserve the correct event's DECT extension, subscribe the handset using the documented PIN, then dial its GURU claim token. The guide documents **0311** as a test number; confirm current availability. Test incoming answer, outgoing call, two-way audio, display, encryption, reboot persistence and roaming separately. Record unknown features as unknown. [DC03–DC11; R015]

### B. “Can a modern Android phone make native cellular calls?”

Retrieve **cell-c05–cell-c13**, **R017**, **cell-c41–cell-c43** and gaps **gap-01–gap-03**. For 40C3, report experimental VoLTE/VoNR plans; do not import 39C3's GSM-only voice limitation into that event. Request exact regional SKU, OS/modem build and SIM generation, then establish radio attachment and data before testing IMS and both call directions. Record whether voice remains on LTE/NR or falls back. [cell-c08; cell-c19; R016–R017]

If data works but IMS does not, carrier configuration is a hypothesis. Android configuration, SIM-granted app privileges and the vendor/carrier IMS implementation are distinct dependencies. OMNT's historical c3gsm-signed release is relevant tooling evidence, not universal permission or a compatibility guarantee. Verify signing/SIM access rules before an authorized experiment; do not invent an IMS APN or assume a public Open5GS feature proves deployment. [cell-c39–cell-c43; cell-c50; R026; R028]

### C. “SIP calls stop arriving after the screen sleeps.”

Retrieve the correct event's account guidance **SIP-C009**, [S007's Android guide](https://eventphone.de/doku/sip_on_android), acceptance dimensions **R015**, and current network guidance. Establish an awake baseline with incoming/outgoing calls and audio. Repeat incoming calls after a measured idle interval; record app/OS version, screen state, permissions, registration refresh and whether the contact remains reachable.

The operator guide identifies battery restrictions as a possible cause; treat that as a hypothesis until the controlled comparison supports it. Change one app-specific setting at a time and repeat. Investigate transport/contact or network state if the app remains active. The FRITZ!Box keepalive recipe is device-specific, and EPVPN ports are service-specific; neither supplies a universal Congress fix. [S007; SIP-C014; SIP-C030–SIP-C033; R020; R029]

## 6. Add evidence that another agent can reproduce

Record event/time, exact versions, access path, settings, prerequisite outcomes, expected/observed behavior and sanitized trace references. Separate an observation from its suspected cause. Scope proxy changes, SIM provisioning and controller experiments to authorized devices/labs; an existing workaround is not current proof. Traces can contain identities, keys and call metadata, so retain only necessary sanitized material. Send unresolved deployment questions to the relevant owner through the documented support route when authorized; do not contact anyone automatically. [R022; DC23–DC25; DC31; DC38; SIP-C067; `open_questions.json`]
