# CCC telephony network knowledge base

Research snapshot: 26 November 2026. Purpose: help people and agents understand the Congress telephone systems, diagnose interoperability failures, and develop support for additional phone models.

## 1. What matters most

Congress telephony comprises several interconnected access networks. A handset can reach the common telephone system through DECT, a SIP client, the event cellular network, or a legacy analog/ISDN line. Each path has its own registration, identity, media and service requirements. The useful unit of compatibility is an exact device configuration performing a particular function on a specified deployment.

For upcoming work, use **40C3 as the target event**, **39C3 as the most recent completed Congress baseline**, and older events as historical evidence. 40C3 is scheduled for 27–30 December 2026 at Hamburg Messe. Its facilities documentation is still work in progress. [S096](https://events.ccc.de/congress/2026/infos/startpage.html) [S002](https://events.ccc.de/congress/2026/infos/facilities/)

The biggest change affecting modern mobile phones is the c3gsm plan for **experimental VoLTE and VoNR at 40C3**. The 39C3 announcement restricted native cellular voice to GSM. Preserve both statements with their event and evidence status: the newer plan is an opportunity to investigate IMS interoperability, not a demonstrated list of supported phones. [S037](https://c3gsm.de/) [S001](https://events.ccc.de/en/2025/12/23/39c3-poc/)

No handset or live network was tested during this research. Compatibility examples are attributed reports. The proposed workflows and engineering priorities below are synthesis, and are labelled separately in the machine data.

## 2. Current plans and historical baseline

| Area | 40C3 published information | Useful 39C3 baseline |
| --- | --- | --- |
| DECT and SIP | Site-wide services and GURU registration announced | Both documented; EPDDI also announced |
| Cellular 2G | c3gsm plans GSM 1800 MHz and GPRS | GSM 1800, with 850 MHz described as a possible addition |
| Cellular 3G | Not planned by c3gsm | Explicitly absent |
| LTE | B2/B25 at 1900 MHz and B40 at 2300 MHz planned | Same bands announced |
| 5G | Data and experimental VoNR planned; facilities names n78 at 3700 MHz | n78 announced |
| Native packet voice | Experimental VoLTE/VoNR planned | Native voice restricted to GSM |
| SIM provisioning | Physical SIMs and eSIMs planned; reuse encouraged | eSIMs announced; some iPhone/SIM-generation combinations needed helpdesk updates |
| Analog and ISDN | No fresh deployment confirmation established in the reviewed sources | EWSD-based network, with fixed physical-line numbers |

Sources for the table are the current operator plan, the event facilities pages, and the dated 39C3 telephony announcement. [S037](https://c3gsm.de/) [S002](https://events.ccc.de/congress/2026/infos/facilities/) [S001](https://events.ccc.de/en/2025/12/23/39c3-poc/) [S027](https://events.ccc.de/congress/2025/infos/facilities.html)

The 40C3 facilities page lists GSM 850 MHz as well as 1800 MHz; the operator homepage currently lists only 1800 MHz. Record the discrepancy and ask c3gsm before relying on 850 MHz. Do not interpret the facilities page's broad handset-support language as a substitute for checking the exact regional SKU. [S037](https://c3gsm.de/) [S002](https://events.ccc.de/congress/2026/infos/facilities/)

## 3. Logical architecture and ownership

| Layer | Components or team | Evidence and implication |
| --- | --- | --- |
| Registration and participant configuration | GURU3 | Self-service extensions, event selection and credentials |
| Configuration synchronization | epmgr | Synchronizes GURU3 state to an on-site or cloud PBX |
| Routing and telephony engine | Yate and YWSD | Logical extension routing, registered SIP contacts, groups and forwarding |
| DECT access | Mitel SIP-DECT, OMM, RFPs; Eventphone/POC | Radio subscription and handset signaling are distinct from extension allocation |
| Cellular access | c3gsm | SIM and radio attachment, packet data and mobile voice have separate requirements |
| Legacy access | c3isdn | Physical ports and exchange configuration, outside the ordinary GURU allocation process |
| IP underlay | NOC | Ethernet/WLAN, addressing, DNS and filtering can determine SIP reachability |

GURU3 and mgr are public code references. Their maintainers describe them as complex reference dumps, discourage treating them as a ready-to-deploy independent system, and request coordination before contributions. [S015](https://github.com/eventphone/guru3) [S016](https://github.com/eventphone/mgr)

YWSD documents PostgreSQL-backed routing and support for multiple Yate servers. Its first stage resolves the logical destinations and their SIP server; the second resolves registered devices and call-waiting state. Groups, delayed ringing, forwarding and multiring are therefore separate from device registration. Repository features do not establish the number of servers, versions or features enabled at a particular Congress. [S017](https://github.com/eventphone/ywsd)

The inspected GURU3 messaging code carries event-scoped updates. DECT updates include a claim token, encryption/display choices, IPEI and UAK; SIP updates include a password and Premium classification; common updates include dialing permission and forwarding. These fields are useful ontology clues. They are not a public agent administration API, and real authentication material must stay outside the research graph. [S097](https://github.com/eventphone/guru3/blob/master/core/messaging.py)

## 4. DECT interoperability

### Regional radio and profile compatibility

The first gate is the radio variant. Classic European DECT uses 1880–1900 MHz; current German allocation documentation confirms that range. Common North American DECT 6.0 equipment instead uses 1920–1930 MHz. The event facilities page's blanket explanation that US DECT uses 2.4 GHz is inaccurate for those common devices. ETSI also specifies optional ISM-band variants, so the correction must not become a claim that DECT can never use 2.4 GHz. [S089](https://www.etsi.org/deliver/etsi_TR/101100_101199/101159/01.02.01_60/tr_101159v010201p.pdf) [S090](https://help.na.panasonic.com/answers/features-and-specifications-telephone-cordless-models-kx-tgu430-kx-tgu432-kx-tgu433/) [S094](https://www.etsi.org/deliver/etsi_en/300100_300199/30017502/02.09.01_60/en_30017502v020901p.pdf) [S095](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/_DL/MobilfunkDectWlanCBFunk/vfg102_2024.pdf?__blob=publicationFile&v=3)

Check **GAP support** in the exact model's vendor documentation. A shared DECT label does not guarantee all calling, display, security or directory functions. GAP's narrowband baseline uses G.726 at 32 kbit/s on the DECT side; this is a different layer from the codec negotiated on a SIP/RTP leg. Wideband/CAT-iq capability introduces further handset and base configuration dependencies. [S086](https://www.etsi.org/deliver/etsi_en/300400_300499/300444/02.05.01_60/en_300444v020501p.pdf) [S088](https://www.etsi.org/deliver/etsi_ts/102500_102599/10252701/01.04.01_60/ts_10252701v010401p.pdf) [S080](https://www.mitel.com/sites/default/files/s3_imports/Devices%20and%20Accessories/Wireless%20Solutions%20and%20Handsets/SIP-DECT%20Multi-Cellular%20Solution/SIP-DECT/8.0SP2/en/SIP_DECT_OM_System_Manual_EN_8.0_SP2.pdf)

### Enrollment has several stages

The currently linked operator workflow is: create the correct event's DECT extension in GURU3; subscribe the handset to a nearby base using the published PIN `0000`; receive a temporary identity/number; then dial the claim token from the extension's key icon. The guide names `0311` as a test number. Check service availability at the target event. The shared subscription PIN, private claim token, SIP password and DECT UAK are separate objects. [S064](https://eventphone.de/blog/2018/08/30/the-new-dect-registration/)

IPEI identifies portable equipment; IPUI and other DECT identities serve network procedures. A dialed extension belongs to a higher layer. Do not infer an exact handset model from a manufacturer-code prefix alone. [S087](https://www.etsi.org/deliver/etsi_en/300100_300199/30017506/02.03.01_60/en_30017506v020301p.pdf) [S076](https://github.com/eventphone/rfpproxy/blob/master/AVM/Program.cs)

### Treat the compatibility list as observations

Eventphone's post-2018 matrix is community-maintained. It separates registration, inbound/outbound calls, caller name/number, encryption and phonebook behavior. Firmware changes can invalidate old results; absence means no reported test. The bundle contains eight representative rows, retaining missing firmware and test dates as null. A failed registration can also prevent downstream tests, so crossed-out feature cells are preserved as reported outcomes rather than interpreted as independent diagnoses. [S063](https://eventphone.de/doku/dect_phone_compatibility_list)

The pre-2018 list belongs to the previous system and is explicitly obsolete. The move from the old Alcatel installation to the newer system changed compatibility substantially. [S093](https://eventphone.de/doku/dect_phone_compatibility_list-old) [S070](https://eventphone.de/blog/2018/12/20/neues-vom-fritzfon-aus-der-dect-werkstatt/)

### Existing engineering work is directly relevant

`eventphone/rfpproxy` reports that it has been used in production to improve unusual handset interoperability by examining and modifying communication between OMM and RFPs. This is an operator-side integration point, not something a normal attendee controls. Its README warns that proprietary parsing is incomplete and technical details may be stale. [S074](https://github.com/eventphone/rfpproxy)

Two concrete code examples are valuable precedents:

- **Motorola S120x:** the `CompressIPUI` documentation describes suspected loss/corruption of trailing IPUI-O bits and a reversible eight-bit identity transformation. It also documents limitations around information-element order, fragmented messages and registration validity when the transformation changes or stops. [S075](https://github.com/eventphone/rfpproxy/blob/master/CompressIPUI/README.md)
- **AVM:** the inspected handler changes a SETUP alerting pattern to `0x41`, with manufacturer-code checks. This illustrates a narrow signaling adaptation. It does not establish present deployment or success for every FRITZ!Fon. [S076](https://github.com/eventphone/rfpproxy/blob/master/AVM/Program.cs)

The 2018 FRITZ!Fon investigation showed that a handset could register yet misinterpret call indication, while the same handset through its vendor base and SIP behaved differently. This is why direct DECT and gateway-mediated SIP need separate test results. [S070](https://eventphone.de/blog/2018/12/20/neues-vom-fritzfon-aus-der-dect-werkstatt/)

### Diagnostics and security settings

Wireshark now documents `dect_dlc`, `dect_nwk`, `dect_mitel_eth` and `dect_mitel_rfp` dissectors from version 4.2.0. Existing fields cover identity, authentication, ciphering, codec negotiation, control responses and media information. Historical requests for a new dissector should be reconciled with this existing support before creating another parser. [S082](https://www.wireshark.org/docs/dfref/d/dect_mitel_eth.html) [S083](https://www.wireshark.org/docs/dfref/d/dect_mitel_rfp.html) [S084](https://www.wireshark.org/docs/dfref/d/dect_dlc.html) [S085](https://www.wireshark.org/docs/dfref/d/dect_nwk.html)

Mitel's security documentation distinguishes radio encryption, SIP TLS, SRTP and OMM–RFP protection. It also describes an authentication-before-ciphering option and compatibility effects of early encryption. These are candidate variables for a controlled operator lab; the documents do not reveal Congress's active settings. Record encryption-off results as such rather than marking encrypted compatibility as passed. [S081](https://www.mitel.com/sites/default/files/s3_imports/Devices%20and%20Accessories/Wireless%20Solutions%20and%20Handsets/SIP-DECT%20Multi-Cellular%20Solution/SIP-DECT/10.1/en/SIP-DECT%20Security%20Guidelines%20Release%2010.1%20Version%201.pdf) [S071](https://eventphone.de/doku/dect_on_fritzfon)

Control-plane captures can contain identities, keys and user activity even when voice is excluded, as a historical Eventphone experiment illustrates. Keep sanitized fixture captures separate from the public knowledge base, with explicit ownership and scope. This is not a statement about current Congress logging. [S072](https://eventphone.de/blog/2019/04/04/caution-on-easterhegg-2019-were-going-to-collect-metadata-of-all-dect-devices/)

## 5. EPDDI and off-site DECT testing

EPDDI extends a temporary event's DECT infrastructure through provisioned routers and RFPs over a VPN. Current documentation says Eventphone uses SIP-DECT newer than 8.1 and supports Mitel generation 3 and 4 RFPs. Generation 2 models such as RFP 32/34/42 are excluded. The numeral in a product name is not a reliable generation test. The complete model families are represented in the graph. [S065](https://eventphone.de/doku/en:epddi)

The published commissioning procedure requires operator creation of the router record and activation/cluster assignment of the RFP. Its English version still specifies a dedicated MikroTik router on RouterOS 6.x long-term, explicitly excluding newer versions. Confirm that requirement before acquiring hardware or changing firmware. One-RFP setups use a /30 LAN, so another client can prevent the RFP from obtaining the expected address. Provisioning also involves one-time key material. [S066](https://eventphone.de/doku/en:epddi-doku) [S067](https://eventphone.de/doku/epddi-doku)

RFP attachment is not radio readiness: the generation-4 LED guide separates OMM connection, DECT synchronization and on-air state. Hardware recovery/reset instructions are available, but ordinary handset debugging should not begin by resetting shared infrastructure. [S069](https://eventphone.de/doku/rfp4g) [S068](https://eventphone.de/doku/rfp3g)

EPVPN is separate and does not provide EPDDI. A permanent DECT test environment therefore needs an explicit arrangement with operators; the existence of permanent SIP service does not supply one automatically. [S014](https://eventphone.de/doku/epvpn)

## 6. SIP phones, applications and gateways

### Configuration authority

For a temporary event, obtain the server and credentials from **the key icon beside that SIP extension in the correct GURU3 event**. The public guide documents `voip6.eventphone.de` for IPv6. It does not publish a complete current Congress-wide codec, RTP-port, TLS/SRTP or registration-policy matrix. EPVPN values must not fill those gaps. [S003](https://eventphone.de/doku/sip_configuration_hints)

Useful operator recipes include:

| Client or platform | Reported recipe or behavior | Qualification |
| --- | --- | --- |
| Linphone Linux AppImage | UDP; media encryption set to None; SIP INFO for the maze service | Dated December 2024 recipe, not a universal protocol restriction |
| FRITZ!Box | Assign the SIP number to the local device and outgoing identity; IPv6 example; approximately one-minute NAT keepalive | Model/FRITZ!OS details still matter |
| Android | Guides for baresip, Linphone, Sipdroid and Zoiper; battery restrictions can affect receiving calls | Reported Android 13 testing is not a matrix for later versions |
| iOS | Guides for Zoiper, Linphone and Groundwire | Record actual application and iOS build |
| Nokia/Symbian | Historical native SIP configuration | The guide targets 26C3 and contains stale settings; preserve as history |

[S005](https://eventphone.de/doku/sip_with_linphone_appimage_on_linux) [S006](https://eventphone.de/doku/sip_on_fritzbox) [S007](https://eventphone.de/doku/sip_on_android) [S008](https://eventphone.de/doku/sip_on_ios) [S012](https://eventphone.de/doku/sip_on_nokia_phones)

A SIP `REGISTER` result and a working phone call are different tests. INVITE/SDP negotiation, RTP in both directions, DTMF, idle incoming calls, re-registration, hold/resume and transfer should be tested individually. An initial 401/407 challenge may be normal authentication behavior; repeated failure after credentials is different. A 488 response calls for inspecting the offered session, not automatically changing a single codec. [S098](https://www.rfc-editor.org/rfc/rfc3261) [S099](https://www.rfc-editor.org/rfc/rfc3264)

DTMF also needs explicit testing. RTP telephone-events are specified by RFC 4733, which replaced RFC 2833; a particular application may instead expect SIP INFO or audio tones. The operator's maze recipe is an example of service-specific behavior. [S100](https://www.rfc-editor.org/rfc/rfc4733) [S005](https://eventphone.de/doku/sip_with_linphone_appimage_on_linux)

### Wi-Fi and IP can fail before SIP starts

The published 40C3 NOC plan offers `40C3` with WPA3 Enterprise/802.1X and `40C3-open` with optional OWE. It describes an IPv6-mostly experiment using NAT64, with special `dualstack` credentials to request both IP families. Default wireless filtering and wired public-address behavior differ. For a Wi-Fi handset, record association, authentication, addressing and DNS before diagnosing the SIP implementation. Follow NOC guidance for any additional wireless equipment. [S030](https://events.ccc.de/congress/2026/infos/network/)

### Policy is not a device failure

At 39C3, ordinary SIP was allowed to receive public-network calls but not originate them; Premium SIP was a separate class. The public incoming prefix was `+49 40 5730830`, followed by the extension. A rejected public destination is therefore not sufficient evidence of a broken handset. Current event eligibility, routing and dialing syntax need operator confirmation. [S001](https://events.ccc.de/en/2025/12/23/39c3-poc/)

## 7. Cellular enrollment, data and native voice

The operator SIM guide provides example network labels such as `CCC event`, `901 70`, `38c3` and `NOR 70`. These are discovery hints, not a complete current per-RAT PLMN specification. If automatic selection fails, it recommends manual selection and checking whether 2G is enabled. After joining, create a GURU3 **GSM handset** extension and dial its displayed token. [S038](https://c3gsm.de/sim/)

The current FAQ specifies data APN **`internet`**. It also documents event-time IMSI lookup with `*#101#` and a support process for obtaining a card's administrative PIN using its IMSI or ICCID. SIM generation matters for recovery information. Do not substitute guessed administrative credentials or expose subscriber identifiers in a public test record. [S039](https://c3gsm.de/faq/)

A useful diagnostic sequence is:

1. SIM/eSIM recognized and usable in the intended slot.
2. Device supports the actual event band and regional radio variant.
3. Network discovery and registration succeed.
4. Packet data session and DNS succeed, using the documented APN.
5. Native voice works in each direction on the observed RAT.
6. SMS is tested independently in each direction.
7. If testing IMS, record IMS registration, VoLTE/VoNR and fallback separately.

This sequence is a proposed testing model. It avoids classifying data connectivity or a 5G status icon as evidence of working native telephony. The distinction is especially important across the 39C3 baseline and 40C3 experimental voice plan. [S001](https://events.ccc.de/en/2025/12/23/39c3-poc/) [S037](https://c3gsm.de/) [S052](https://source.android.com/docs/core/connect/ims)

### iPhone and SIM-generation issues

The 39C3 announcement identifies an issue with CCC SIM cards of an unspecified generation in iPhones and directs affected users to update or replace the card. It does not name a complete affected device list, OS matrix or root cause. Preserve those unknowns. Apple's generic private LTE/5G documentation covers data-only operation under defined OS/network conditions; it does not certify c3gsm compatibility or explain that incident. [S001](https://events.ccc.de/en/2025/12/23/39c3-poc/) [S053](https://support.apple.com/guide/deployment/support-for-private-5g-and-lte-networks-depac6747317/web)

### Mobile software and older deployments

Historical sources establish Osmocom for 2G/3G and NextEPC for 4G at 36C3. Camp 2019 material describes Ericsson RBS6402 radios and an `osmo_dia2gsup` bridge between the LTE subscriber interface and OsmoHLR. These are useful architecture precedents, not evidence of the 40C3 core. [S044](https://events.ccc.de/en/2019/12/22/c3gsm-wants-you-to-test-yesterdays-future-today/) [S058](https://people.osmocom.org/laforge/slides/cccamp2019-how_the_camp_lte_works.pdf)

Similarly, OsmoMSC and Open5GS documentation explain software interfaces and capabilities. Their existence must not become an assertion that a particular version, IMS implementation or RAN product is deployed at Congress. [S056](https://github.com/osmocom/osmo-msc) [S057](https://downloads.osmocom.org/docs/latest/osmomsc-usermanual.pdf) [S061](https://open5gs.org/open5gs/features/)

Older Congress records contain PLMNs, radio channels and codec restrictions that should remain historical. For example, 35C3/36C3 information discusses older phones whose voice behavior differed from SMS because of codec support. A model name reused for a later reissue cannot inherit that finding automatically. [S043](https://events.ccc.de/congress/2019/wiki/index.php/Static:GSM) [S045](https://events.ccc.de/congress/2018/wiki/index.php/Static:GSM)

## 8. The strongest path for modern cellular models

This is an engineering proposal grounded in the current 40C3 plan and platform documentation.

**Build an IMS interoperability matrix with c3gsm.** For each exact handset/OS/modem/SIM tuple, establish ordinary data first, then IMS registration and both directions of voice. Record whether a successful call stays on LTE/NR or falls back, and whether the second SIM changes behavior. Request operator-side observations when the handset cannot reveal the failure stage. [S037](https://c3gsm.de/) [S052](https://source.android.com/docs/core/connect/ims)

**Investigate authorized carrier configuration.** Android supports carrier configuration supplied by an appropriately signed app, with permissions rooted in UICC access rules. Configurable areas include VoLTE/IMS behavior. The vendor or carrier IMS implementation remains a separate dependency and can involve the modem. This is a controlled route to examine, not a promise that one setting unlocks every phone. [S050](https://source.android.com/docs/core/connect/carrier) [S051](https://source.android.com/docs/core/connect/uicc) [S052](https://source.android.com/docs/core/connect/ims)

**Start with existing measurement tooling.** OpenMobileNetworkToolkit supports radio/device/SIM inspection and privileged configuration functions. Its release history contains a 38C3 prerelease explicitly signed for c3gsm SIM cards. Match the current build signature and SIM access rules; do not assume the historical package is the correct present release. [S048](https://github.com/omnt/OpenMobileNetworkToolkit) [S049](https://github.com/omnt/OpenMobileNetworkToolkit/releases)

**Treat SIM profile state as a test variable.** pySim documents a generic Qualcomm X55/sysmoISIM-SJA2 case in which invalid SUCI-related files can disable 5G. This supports inspecting card-generation and file-state differences with authorization; it is not evidence that SUCI caused the Congress iPhone issue. Keep lab examples, hypotheses and event diagnoses distinct. [S054](https://downloads.osmocom.org/docs/pysim/master/html/) [S055](https://downloads.osmocom.org/docs/pysim/master/html/suci-tutorial.html)

## 9. Analog and ISDN endpoints

At 39C3, c3isdn offered German analog a/b lines, BRI using Uk0/4B3T with EDSS1 in point-to-multipoint mode, and E1 PRI with EDSS1. Numbers followed the internal `91xxx` pattern and were fixed to physical lines rather than registered in GURU. [S027](https://events.ccc.de/congress/2025/infos/facilities.html)

The operator's 39C3 presentation abstract identifies Siemens EWSD switching, Nokia EKSOS V5 access multiplexers and an SDH ring carrying E1. Services included voice, fax, dial-up access and video telephony. The abstract was reviewed; detailed video-only topology and capacity were not extracted. [S028](https://media.ccc.de/v/39c3-isdn-pots-telephony-at-congress-and-camp)

For an unfamiliar phone, determine the electrical interface, power needs, signaling variant and required network termination before considering a connector adapter. Uk0 and an S0 handset connection are different interfaces; confirm the NTBA arrangement. A fax or modem working across one route does not establish performance across all transcoded or packet paths. These are test-planning implications, not newly observed failures. [S027](https://events.ccc.de/congress/2025/infos/facilities.html) [S029](https://eventphone.de/blog/2024/12/22/38c3-illegal-instructions-isdn-version/)

## 10. Directories, numbering and application integration

Public LDAPv3 directory service is documented at `guru3.eventphone.de`, ports 389 and 636, with base `dc=eventphone,dc=de`. `cn` and `telephoneNumber` carry the extension, `sn` the name, `l` the location and `ou` the event. Select the event explicitly because EPVPN and temporary events can coexist. Directory bind settings are distinct from SIP credentials. [S020](https://eventphone.de/doku/ldap_phonebook)

CardDAV exposes read-only event phonebooks through HTTPS at `guru3.eventphone.de`; edits to one's published entry belong in GURU. Public LDAP and CardDAV implementation repositories provide integration references. [S021](https://eventphone.de/doku/carddav_phonebook) [S022](https://github.com/eventphone/guru3-ldap) [S023](https://github.com/eventphone/guru3-carddav)

The generic temporary-event allocation guide reserves 1000–1999 for organization/venue, 2000–2099 for POC, 2100–9899 for participants and 9900–9999 for special services. Short service numbers, leading zeros and the legacy network are exceptions to any simplistic four-digit schema. Absence from a public phonebook does not prove that a number is free. [S024](https://eventphone.de/doku/number_ranges)

Useful documented service identities include network announcement `0310`, own-number announcement `8330`, and maze `2089`. Availability is time- and deployment-dependent. A November 2026 status page marks 8330 offline, while the 39C3 event announcement advertised it. Test with a designated reachable extension if the diagnostic service is unavailable. [S026](https://eventphone.de/doku/special_extensions)

The `hotline` repository demonstrates Yate-backed applications with Tcl/Python, DTMF interaction and upstream SIP registration. `python-yate` exposes Yate's external-module protocol. These can help build controlled test services, with EPVPN suggested by the example project as a development environment. [S018](https://github.com/eventphone/hotline) [S019](https://github.com/eventphone/python-yate)

## 11. EPVPN is useful but separate

The new EPVPN platform entered production on 17 October 2026 and replaced the previous system. Current documentation provides event-like features such as groups, announcements and internal forwarding; some older SIP-page prose still describes its predecessor. [S013](https://eventphone.de/blog/2026/11/07/epvpn-ist-umgestellt/)

The current EPVPN guide gives dual-stack `hg.eventphone.de`, IPv4-only `hg4.eventphone.de` and IPv6-only `hg6.eventphone.de`; UDP port 5060 or TCP/TLS 5061; and RTP ports 10000–20000. It acknowledges TLS/SRTP difficulties in some configurations. There is no PSTN dial-out or EPDDI. Event interconnection prefixes and cross-network forwarding policy belong to this specific service's documentation. These values are preserved in the graph, without applying them to Congress by default. [S014](https://eventphone.de/doku/epvpn)

A permanent extension reservation is also distinct from EPVPN. Reservation policy concerns retaining a number across events; it does not define a continuously available radio or SIP service. [S035](https://eventphone.de/blog/permanent-extension/)

## 12. How agents should use this knowledge

The complete dataset contains sources, reified claims, representative compatibility observations, conflict records, open questions and an empty field-test template. The JSON-LD graph deliberately attaches scope and evidence to each statement instead of publishing unqualified deployment triples.

Retrieve in this order:

1. Match the requested event and access technology.
2. Retrieve current operator instructions for that event.
3. Match the exact device configuration and requested feature.
4. Look for observations with known test conditions.
5. Use generic standards, code and historical examples to generate hypotheses.
6. Return an action with the supporting sources and the next observation needed to confirm it.

A useful diagnosis might be: "The handset has a reported registration success but an incoming-answer failure; reproduce incoming setup with the same firmware and compare its signaling with a working control." It should not be: "The brand supports DECT, therefore it works."

Store extension allocation, radio subscription, active SIP contact, SIM profile, phonebook entry and service entitlement as separate entities. Treat encryption-off and a vendor-base gateway as explicit conditions. Preserve unknown results and missing firmware rather than filling them with guesses.

## 13. Recommended engineering backlog

| Priority | Deliverable | Why it helps | Completion evidence |
| --- | --- | --- | --- |
| 1 | Exact device and SIM inventory plus common test record | Makes model reports comparable | Reproducible configuration and feature results |
| 1 | Eventphone/c3gsm agreed test extensions and trace procedure | Gives a controlled reference path | Same known-good control passes before and after experiments |
| 1 | SIP profile and Wi-Fi diagnostic worksheet | Resolves many configuration and idle-reachability failures | Incoming and outgoing audio after idle and reboot |
| 1 | 40C3 experimental IMS matrix | Directly addresses modern phones without dependable GSM voice | IMS registration, native calls, observed RAT and fallback results |
| 2 | DECT failure corpus and Wireshark field coverage review | Uses existing tooling and isolates signaling differences | Sanitized paired traces and a minimal reproducible case |
| 2 | Scoped vendor/proxy fix proposal | Converts a diagnosis into a narrow compatibility improvement | Regression test against a working handset and rollback evidence |
| 2 | Directory adapter recipes | Improves practical usability after calls work | Correct event phonebook, number/name mapping and refresh |
| 3 | Gateway profiles for otherwise unsuitable handsets | Offers another connection path when direct interoperability is blocked | Explicit gateway path and confirmed RF/network arrangement |

These are proposed work items, not commitments from the network operators.

## 14. What still needs operator knowledge

The most consequential missing inputs are the actual 40C3 cellular/IMS stack and per-RAT identifiers; tested handset/SIM combinations for packet voice; the precise 39C3 iPhone SIM problem; active OMM/RFP and proxy builds; event SIP codec/security policy; a supported DECT lab arrangement; and a fresh legacy-network deployment plan.

The bundle's `open_questions.json` turns these into role-specific questions. Eventphone directs device support to its POC helpdesk or GURU support system and email `support@eventphone.de`; its Mastodon account is for announcements. c3gsm lists `ticket@c3gsm.de`. Repository maintainers ask contributors to coordinate the appropriate target before submitting changes. No outreach has been sent. [S031](https://eventphone.de/doku/) [S037](https://c3gsm.de/) [S015](https://github.com/eventphone/guru3) [S016](https://github.com/eventphone/mgr)

## 15. Further primary reading

The source catalog includes operator documentation, original source repositories, vendor manuals, standards and historical event material. Video landing pages are distinguished from watched/transcribed content. Eventphone's index identifies the telephone segment of the 39C3 infrastructure review at 26:13–39:23 and the 38C3 segment at 23:25–33:26; these are useful next sources for a deeper retrospective. [S032](https://eventphone.de/blog/vortrage-videos/) [S101](https://media.ccc.de/v/39c3-infrastructure-review) [S102](https://media.ccc.de/v/38c3-infrastructure-review)

For architecture and compatibility history, the 2019 new-system talk, the 36C3 DECT investigation and the 2024 Howto Eventphone talk form a useful sequence. The 39C3 ISDN/POTS talk supplies the legacy-system perspective. Exact current deployment inventory still requires current operator evidence. [S034](https://media.ccc.de/v/eh19-179-das-neue-eventphone-poc-telefonsystem) [S073](https://media.ccc.de/v/36c3-10576-mifail_oder_mit_gigaset_ware_das_nicht_passiert) [S033](https://media.ccc.de/v/eh21-56-howto-eventphone) [S028](https://media.ccc.de/v/39c3-isdn-pots-telephony-at-congress-and-camp)
