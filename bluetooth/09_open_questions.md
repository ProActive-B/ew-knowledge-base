# 9. Open questions

What the Bluetooth protocol and its ecosystem should fix that they currently
do not. This section is the standards-body, regulatory, and advocacy-group
hook: each open question is a discrete, citable, and measurable ask formatted
so it can be lifted directly into an IETF Internet-Draft, a NIST comment-period
submission, or a policy white paper without significant rewriting.

The ten questions below were selected from the inventory assembled across
§01–§08. Questions are ordered by the depth of structural change required,
from the most tractable near-term asks to the most architecturally demanding.

---

## OQ-01 — RPA rotation is structurally defeated by stable advertising payloads

**Symptom.** Resolvable Private Address (RPA) rotation, introduced in Core
4.0 and refined through Core 5.4, is the Bluetooth SIG's primary mechanism
for preventing passive tracking of LE devices `[ref:bt-core-5-4]` Vol 6
Part B §1.3.2.2. Becker, Li, and Starobinski demonstrated in 2019 that a
passive observer who correlates advertising payload content — Local Name, TX
Power Level, Manufacturer Specific Data, and Service UUID lists — across
address-rotation boundaries can re-identify the same physical device with
high confidence, defeating RPA rotation without resolving the private address
`[ref:becker2019ble]`. The adversarial capability requires only commodity
Bluetooth scanning hardware and the ability to passively observe three fixed
advertising channels. At the Core specification's recommended maximum rotation
interval of 900 seconds (Core 5.4 §10.7.2.2), a single 15-minute observation
epoch provides enough payload-stable frames to establish a trackable
fingerprint before the address changes.

**Root cause.** The Core specification mandates that the LE address rotate
but places no normative obligation on the advertising payload to rotate
concurrently. Core 5.4 Vol 3 Part C §11.1 defines the AD structure types
that populate AdvData and ScanRspData; none of their entries carries a
normative rotation requirement. The Encrypted Advertising Data mechanism
(EAD, Core 5.4 Vol 3 Part C §11.9), added in 2023, would prevent payload
fingerprinting by encrypting AdvData, but it is optional, requires Core 5.4
silicon, and as of 2026 has minimal deployment in shipping consumer devices
`[ref:bt-core-5-4]`.

**Why it has not been fixed.** Payload rotation is architecturally more
complex than address rotation: the Local Name, Manufacturer Specific Data,
and Service UUID lists are typically set by the host application once at boot.
Tying them to the RPA rotation timer requires changes to the HCI advertising
API contract, the GATT server state machine, and — for beacons and IoT sensors
with constrained firmware — the application layer. The SIG has documented this
gap in developer guidance but has not promoted payload-concurrent rotation to
a normative requirement in Core 5.4. Vendor incentives also work against it:
stable payload data simplifies interoperability testing.

**Proposed remediation.**

- Short-term (operator-side, achievable today): Operators deploying LE
  devices with privacy requirements should audit whether device firmware
  refreshes advertising payload at each RPA rotation boundary. Devices that
  do not should be restricted to non-advertising roles or compensated with
  network-level controls that prevent sustained observation from a fixed
  vantage point.
- Medium-term (vendor / integrator, 1–3 years): Vendors should architect
  advertising-data management so that Local Name, Manufacturer Specific Data,
  and TX Power Level are regenerated as part of each RPA rotation event. The
  OS-level primitives for this exist on modern iOS and Android; device-class
  firmware (CGM, beacon, IoT sensor) should adopt the same pattern.
- Long-term (spec revision, 3–10 years): A future Core revision should
  promote payload-concurrent rotation from a developer recommendation to a
  normative SHOULD or SHALL, at minimum for devices using the Peripheral role
  in a General Connectable or General Broadcast mode. Alternatively, a
  mandatory default-on scope for Encrypted Advertising Data in sensitive
  profile categories (medical, industrial) would render the payload-stable
  fingerprinting attack moot.

**Standards-body venue.** Bluetooth SIG Generic Access Profile (GAP)
Working Group for the normative payload-rotation requirement. Bluetooth SIG
GATT Profile Working Group for the per-profile sensitive-use EAD mandate.
NIST NCCoE Privacy Engineering program for reference architecture guidance
on LE advertising privacy for healthcare-class devices (overlapping with NIST
SP 800-187 successor work).

**Open question.** Becker et al. measured payload-correlation tracking on a
controlled device set in 2019 `[ref:becker2019ble]`. What is the current
distribution of payload-rotation discipline across device classes — medical
wearables, consumer audio, IoT sensors, asset beacons — in shipping products
as of 2024–2026? No published study has repeated the Becker et al. protocol
against the current generation of Core 5.3/5.4 devices to quantify how much
the iOS 14 / Android 12 payload-rotation improvements have reduced the
trackable population.

---

## OQ-02 — LE Legacy pairing has no deprecation calendar

**Symptom.** LE Legacy pairing, specified in Core 4.0 and present
unmodified through Core 5.4 `[ref:bt-core-5-4]` Vol 3 Part H §2.3.4,
derives the session encryption key from a Temporary Key (TK) of at most
20 bits of entropy (for Passkey Entry) or zero bits of entropy (for Just
Works). Ryan demonstrated in 2013 that the full pairing exchange captured
passively is sufficient to brute-force the TK offline; the attack was
reduced to a publicly available tool (`crackle`) and commodity hardware
`[ref:ryan2013ble]`. LE Secure Connections (LESC), introduced in Core 4.2
(2014), replaces TK with an Elliptic Curve Diffie-Hellman key exchange
(P-256) and closes the brute-force vector definitively. However, if either
peer declares SC=0 in the SMP AuthReq field, the pairing falls back to
Legacy — no enforcement barrier prevents a device manufactured in 2026 from
accepting a Legacy-pairing session with a peer that omits the SC flag
`[ref:bt-core-5-4]` Vol 3 Part H §3.5.1.

**Root cause.** The Core specification retains Legacy pairing support for
backwards compatibility with Core 4.0–4.1 devices that predate LESC. There
is no Core-specified date or minimum-revision beyond which Legacy support
may be rejected. The fallback behavior is normative: a Responder that
supports LESC must still accept a Legacy-pairing Initiator unless the
Responder has been configured to reject Legacy explicitly — and no standard
HCI command mandates that rejection posture.

**Why it has not been fixed.** The installed base of Core 4.0/4.1 devices
that do not support LESC includes medical and industrial equipment with
long operational lifetimes. A normative deprecation would require
interoperability-testing against that population. SIG errata and new Core
revisions have not attached a formal end-of-life date to Legacy pairing;
the result is that a thirteen-year-old attack remains a valid exploit path
against any new device that accepts a Legacy-pairing initiator.

**Proposed remediation.**

- Short-term: Integrators should configure devices to reject Legacy pairing
  by setting SC=1 in AuthReq and implementing host-side enforcement that
  aborts pairing if the peer responds with SC=0. This is a configuration
  choice, not a spec change.
- Medium-term: The SIG should publish a formal profile-level mandate requiring
  all new QDID submissions for LE peripherals targeting Core 4.2+ profiles to
  reject Legacy-pairing fallback, with documentation of any deliberate
  exceptions for named backwards-compatibility use cases.
- Long-term: A future Core revision — proposed for Core 6.x — should declare
  LE Legacy pairing deprecated with a named end-of-support milestone tied to
  a calendar year. The deprecation should appear in the same section of the
  Core spec as the Legacy-pairing procedure (Vol 3 Part H §2.3.4), not only
  in an errata footnote.

**Standards-body venue.** Bluetooth SIG Security Working Group for the
deprecation timeline and Core revision. Bluetooth SIG QDID Qualification
process for the certification-gate that enforces Legacy rejection for new
submissions.

**Open question.** What fraction of the active installed base of Bluetooth LE
peripherals — across medical, consumer audio, and IoT categories — remains
incapable of LESC because they run Core 4.0 or 4.1 firmware? No public
measurement study has sampled the on-air SMP AuthReq field distribution at
scale to answer this. An answer would inform whether the deprecation
transition window should be 3 years or 10 years.

---

## OQ-03 — Controller-firmware qualification does not require protocol-level fuzz coverage

**Symptom.** BrakTooth (2021) disclosed critical LMP parser vulnerabilities
across 13 SoC vendors simultaneously `[ref:garbelini2021braktooth]`.
SweynTooth (2020) disclosed BLE Link Layer parser bugs across 11 SoC vendors
`[ref:garbelini2020sweyntooth]`. Both disclosures used commodity Nordic
Semiconductor hardware and open-source fuzzing frameworks to find bugs that
had been present in shipped production firmware for years — across devices
deployed in medical, industrial, and automotive applications. BlueBorne (2017)
demonstrated that the same structural audit gap existed in host-side stacks
`[ref:seri2017blueborne]`. The recurrence across three independent disclosure
events spanning 2017–2021 is evidence of a systemic certification gap, not
isolated implementation errors.

**Root cause.** The Bluetooth SIG Qualification program (QDID) tests
interoperability — whether a conforming implementation connects to and
exchanges data with another conforming implementation. It does not require
any form of adversarial input testing, fuzz coverage report, or
negative-test corpus. Core 5.4 specifies the LMP opcode set (Vol 2 Part C)
and the LL PDU type space (Vol 6 Part B §2.4.2) — both of which have
extended opcode namespaces that must be handled correctly including for
out-of-spec inputs — but the qualification test suite does not exercise
boundary or invalid-input cases systematically `[ref:bt-core-5-4]`.

**Why it has not been fixed.** Adding protocol-level fuzz coverage as a QDID
gate requires physical hardware test infrastructure at the test laboratory,
not just protocol conformance suites. The SIG qualification framework is
designed around the Profile Tuning Suite (PTS) model — software that drives
standard HCI commands and verifies responses. Fuzzing physical radio targets
requires specialized tooling, coordination across SIG-approved test houses,
and definition of a coverage metric. The commercial pressure on qualification
test houses is speed and throughput, not adversarial coverage. No SIG member
company has formally proposed a fuzz-coverage artifact requirement for QDID
submission.

**Proposed remediation.**

- Short-term: Vendors should add protocol-level fuzzing of physical LMP and
  BLE LL parser targets as an internal release gate, independent of SIG
  certification requirements. The tooling exists; the process commitment is
  the missing element.
- Medium-term: The SIG Qualification Working Group should define a minimum
  fuzz-coverage artifact — a signed statement naming the fuzzer(s) run, the
  PDU-type coverage achieved, and the duration — as a required QDID submission
  component. This does not require the SIG to operate fuzz infrastructure; it
  shifts the obligation to the submitting vendor.
- Long-term: FCC Part 15 device authorization rules for Bluetooth-emitting
  devices, and parallel ETSI EN 300 328 certification requirements in Europe,
  should require a security-assessment artifact alongside the RF emissions
  measurements. A fuzz-coverage report is the appropriate artifact for the
  controller-firmware surface.

**Standards-body venue.** Bluetooth SIG Qualification Working Group for the
QDID artifact requirement. FCC Office of Engineering and Technology (OET) for
the Part 15 rule revision. ETSI TC ERM for the EN 300 328 / EN 303 645 update.
CISA for coordination across the IoT vendor community on adoption timelines.

**Open question.** The BrakTooth and SweynTooth researchers demonstrated that
their fuzz campaigns found critical bugs within days of first run against
physical hardware `[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`.
What is the relationship between fuzz campaign duration, PDU-type coverage, and
bug discovery probability for a representative sample of BLE SoC vendors? A
systematic study of fuzz-to-discovery curves for LMP and LL parsers across
vendor chipset generations would provide the empirical basis for a defensible
QDID coverage minimum.

---

## OQ-04 — Core specification revisions ship without a Privacy Considerations section

**Symptom.** Every Bluetooth Core revision includes a Security Considerations
section (Core 5.4 Vol 1 Part A §3) that enumerates security properties and
known limitations of the specification `[ref:bt-core-5-4]`. No Core revision
includes a Privacy Considerations section. Privacy implications of new
features — LE Coded PHY's range extension, Extended Advertising's larger
payload capacity, Periodic Advertising's stable sync-handle, LE Direction
Finding's location-resolution capability — are introduced without a structured
analysis of what new passive observation capability each feature grants to an
adversary. RFC 6973 established the IETF's privacy consideration framework
for protocol specifications; no equivalent exists in the Bluetooth Core
governance process.

**Root cause.** The Core specification's structure is inherited from a
security-only era: the SIG Security Expert Group (SEG) reviews Core revisions
for cryptographic correctness and vulnerability to named attack classes.
Privacy review — the assessment of identifier stability, payload minimization,
and linkability surfaces — is not a formal gate in the Core revision process.
The SEG's mandate covers protocol security; privacy advocacy has not been
formally chartered as a parallel function within the SIG governance structure.

**Why it has not been fixed.** The SIG is an industry consortium whose members
are primarily device manufacturers and chipset vendors. A Privacy
Considerations section that names new tracking capabilities in proposed
features creates an explicit record of known privacy harms — a business-facing
risk for member companies. Absent a regulatory requirement or an explicit
member-company mandate for privacy review, the SIG's governance process has
no incentive to add this gate.

**Proposed remediation.**

- Short-term: The SIG's developer guidance documents (published alongside
  Core revisions) should include a privacy-impact summary for each new
  advertising or identifier feature introduced. This does not require a Core
  revision — it is editorial.
- Medium-term: The SIG should formally charter a Privacy Review Working Group
  (parallel to the SEG) to review all new Core features against a defined
  privacy framework (proposed: RFC 6973 vocabulary translated into Bluetooth
  LE terms). Working group output should be a Privacy Considerations section
  in each Core revision.
- Long-term: The FTC, under its 2024 Commercial Surveillance rulemaking
  trajectory, should require that wireless protocol specifications with
  consumer-device application volumes above a defined threshold (the Bluetooth
  market volume of 7 billion annual shipments `[ref:bt-sig-market-2024]`
  clearly qualifies) include a public privacy-impact analysis as a condition
  of the spec being cited in FCC device certifications.

**Standards-body venue.** Bluetooth SIG governance body for the Privacy
Review WG charter. FTC Bureau of Consumer Protection for regulatory coupling
to commercial surveillance rulemaking. IETF Privacy Considerations WG
(the steward of RFC 6973's framework) for vocabulary and process
harmonization.

**Open question.** RFC 6973 was published for the IETF protocol context; its
threat model assumes Internet-routable identifiers and transport-layer
protocols. What is the minimum adaptation needed to apply the RFC 6973 privacy
threat model to Bluetooth LE advertising — a broadcast, proximity-scoped,
non-routed identifier system? An IETF informational document translating RFC
6973 to the BLE advertising context, analogous to RFC 7844's application of
privacy principles to DHCP, would provide the vocabulary anchor for both SIG
and regulatory processes.

---

## OQ-05 — Patch-update transparency for Bluetooth firmware is voluntary and unstructured

**Symptom.** A device owner has no standard mechanism to determine how long
their device's Bluetooth controller firmware has been unpatched against a
named CVE class. The KNOB errata (2019), BIAS errata (2020), and BLUFFS
errata (2023) each required vendors to ship firmware incorporating the fix
`[ref:antonioli2019knob]` `[ref:antonioli2020bias]` `[ref:antonioli2023bluffs]`.
The gap between errata publication and device firmware availability has been
months to years across all three cases; embedded IoT platforms with proprietary
host stacks have had inconsistent uptake. No public registry maps a device's
Bluetooth QDID to its current patch state against known CVE classes, so an
operator who wants to audit whether a specific deployed device is exposed to
KNOB, BIAS, or BLUFFS must manually correlate the device's chipset identity,
firmware version string, and the vendor's CVE advisory history.

**Root cause.** FCC Part 15 device authorization does not include a
patch-cadence disclosure requirement for Bluetooth-emitting devices. The SIG
QDID database records interoperability qualification at a point in time; it
does not carry a live CVE-to-patch mapping. Vendors have no regulatory or
contractual obligation to publish a machine-readable firmware version to
CVE-patch-status record for each supported device.

**Why it has not been fixed.** Patch disclosure commitments create public
accountability surfaces: a vendor who commits to a 90-day firmware delivery
SLA and misses it has a documented failure. The industry default is to publish
security advisories without binding SLAs, leaving the gap between CVE
publication and deployed patch unmonitored. FCC and FTC enforcement actions
in the IoT security space have not yet targeted Bluetooth-specific
patch-cadence failures.

**Proposed remediation.**

- Short-term: Vendors should voluntarily publish a machine-readable firmware
  version to CVE-status table per device model, in a format analogous to the
  NIST NVD CPE/CVE match. The CNA process already produces CVE identifiers
  for Bluetooth vulnerabilities; the missing element is a vendor-side product
  table that maps device models to affected chipset / firmware versions.
- Medium-term: The FTC "Guides Concerning Use of Endorsements and
  Testimonials" trajectory, and the FCC's IoT labeling program (the U.S.
  Cyber Trust Mark, announced 2023), should require that Bluetooth-class
  devices disclose a minimum supported-firmware lifetime and a CVE-response
  SLA as a condition of carrying the Trust Mark label.
- Long-term: ETSI EN 303 645 §5.5 (keep software updated) should be
  amended to require a machine-readable, publicly accessible firmware version
  to security-patch mapping for all consumer IoT devices including
  Bluetooth-emitting ones. This amendment is within ETSI TC CYBER's current
  mandate.

**Standards-body venue.** FTC Bureau of Consumer Protection for the U.S.
commercial-device transparency obligation. FCC Consumer and Governmental
Affairs Bureau for the Cyber Trust Mark label requirements. ETSI TC CYBER
(responsible for EN 303 645) for the European consumer IoT standard update.
NIST NCCoE for a reference architecture demonstrating the firmware-version to
CVE-status disclosure schema.

**Open question.** What is the empirical patch-deployment rate for the KNOB,
BIAS, and BLUFFS errata across the global installed base of BR/EDR devices,
measured as the fraction of active devices running firmware that incorporates
each errata's mandatory minimum behavior? No public field measurement study
has scanned a representative sample of advertising or inquiry-scanning devices
and correlated their firmware-inferred versions against the known errata
timelines. This measurement gap is the reason §06 and §08 recommendations
on patch monitoring remain advisory rather than evidence-grounded.

---

## OQ-06 — Cross-platform unwanted-tracker detection deployment is uneven

**Symptom.** The AirTag stalking problem, documented by Heinrich et al. in
the AirGuard Android study `[ref:heinrich2022airguard]`, demonstrated that
BLE-based location trackers can be used for non-consensual surveillance of
individuals who lack software capable of detecting the tracker's advertising
presence. The Detecting Unwanted Location Trackers (DULT) specification,
formally adopted by the Bluetooth SIG in 2024 `[ref:dult-spec-2024]`,
defines a cross-platform tracker detection protocol: compliant trackers must
implement a standardized GATT service UUID, rotate advertising identifiers
on a defined schedule, and emit audible alerts when separated from their owner.
However, DULT adoption requires tracker vendors to implement the spec, phone
OS vendors to implement the detection-side scanning, and regulators to mandate
compliance — all three conditions are partially met at most as of 2026.

**Root cause.** DULT is a voluntary specification; no regulatory body has yet
issued a binding mandate requiring tracker manufacturers to comply. Apple's
Find-My and Google's Find My Device ecosystems have independently deployed
unwanted-tracker detection for their own trackers but the cross-vendor
coverage — detecting a Samsung SmartTag via an iPhone's DULT implementation,
or detecting a third-party DULT-compliant tracker via a non-Apple, non-Google
Android distribution — remains unverified in any public independent study.

**Why it has not been fixed.** Tracker vendors who derive value from the
tracking capability have commercial incentives to delay or selectively
implement DULT. Platform vendors (Apple, Google) have implemented detection
for their own ecosystems, which creates a false impression of completeness
without guaranteeing cross-vendor detection. The DULT specification is the
correct technical mechanism; the gap is enforcement and adoption breadth.

**Proposed remediation.**

- Short-term: OS vendors should integrate DULT-compliant scanning for all
  devices on platform releases within 18 months of the spec's formal adoption,
  and publish the list of tracker identifiers (service UUIDs) their scanning
  covers.
- Medium-term: The FTC should issue guidance — under its Section 5 unfair
  practices authority — that shipping a BLE-capable location tracker without
  DULT compliance constitutes an unfair commercial practice against the victims
  of non-consensual tracking. This framing is consistent with the FTC's 2021
  publication on connected device security.
- Long-term: DOT, under its vehicle safety authority and its interest in
  cargo and vehicle tracking, should mandate DULT compliance for any BLE-
  based tracker sold in commerce for use in or on vehicles or shipping
  containers in the United States. The NHTSA has existing authority over
  vehicle-safety-adjacent radio devices.

**Standards-body venue.** Bluetooth SIG DULT Working Group for specification
maintenance and adoption tracking. FTC Bureau of Consumer Protection for the
unfair-practices guidance. DOT / NHTSA for the vehicle-context mandate. CISA
for coordination with critical-infrastructure operators who face tracker-class
threats to supply-chain visibility.

**Open question.** What is the actual cross-vendor detection coverage of
DULT-implementing platform scanners as of 2025–2026? Specifically: does an
iPhone running current iOS detect a DULT-compliant Samsung Galaxy SmartTag+,
and does a Google-Pixel device running Android 14 detect an Apple AirTag
that is not paired to any Apple ID? An independent interoperability study of
cross-vendor DULT detection — using public DULT test vectors, disclosed by
the SIG — would establish the baseline against which deployment progress can
be measured.

---

## OQ-07 — Cross-protocol identifier rotation between BD_ADDR and Wi-Fi MAC lacks a coordination forum

**Symptom.** §03 of this monograph documents the widely-observed
implementation characteristic that dual-radio chipsets assign Bluetooth
BD_ADDR and Wi-Fi MAC from the same IEEE OUI block, with the last byte
differing by a small, often fixed offset `[ref:bt-core-5-4]`. A passive
observer who captures a device's BD_ADDR from a Bluetooth inquiry response or
LE advertising PDU can infer the device's probable Wi-Fi MAC address and
correlate it across wireless observation streams, collapsing identifier
rotation on one protocol if the other is not simultaneously rotating. RFC
7844 `[ref:rfc7844]` established DHCP anonymity profiles as the IETF-side
response to Wi-Fi MAC-based tracking; no equivalent cross-protocol document
addresses the BD_ADDR / Wi-Fi MAC linkage on dual-radio chipsets.

**Root cause.** The Bluetooth SIG and IEEE 802.11 Working Group are
independent standards bodies. Identifier rotation policies for LE (RPA,
Core 5.4 §10.7.2.2) and for Wi-Fi (Wi-Fi Alliance randomized MAC profiles,
IEEE 802.11 Privacy SB) are developed without coordination. Chipset vendors
assign address blocks for both radios from the same OUI pool as an
engineering convenience; no standard prohibits this. The result is a
cross-protocol linkability surface that neither the SIG nor IEEE individually
owns as a problem.

**Why it has not been fixed.** Cross-standards-body coordination is
structurally difficult; neither body has chartered a working group that covers
the intersection of BLE identifier rotation and Wi-Fi MAC randomization
simultaneously. IETF work on privacy-preserving identifier assignment (RFC
7844, the privacy considerations for IEEE 802.11e, and related work) has not
been extended to cover the Bluetooth-to-Wi-Fi cross-protocol linkage because
the IETF does not standardize Bluetooth. The chipset-vendor community has no
regulatory or standards pressure to decouple address assignment.

**Proposed remediation.**

- Short-term: Chipset vendors should document their BD_ADDR / Wi-Fi MAC
  address assignment policy in their device product briefs, specifically
  whether the two addresses are generated from a deterministic offset from
  the same base value.
- Medium-term: The Wi-Fi Alliance Privacy Sub-Group and the Bluetooth SIG
  privacy working function should coordinate a joint informational document
  describing the cross-protocol linkage risk and recommending address
  assignment disciplines that decouple BD_ADDR from Wi-Fi MAC on dual-radio
  chipsets (for example: draw the two addresses from independent random seeds
  at provisioning time, with independent rotation schedules when rotation is
  active).
- Long-term: An IETF informational RFC extending the RFC 7844 privacy
  framing to the BD_ADDR / Wi-Fi MAC cross-protocol case would anchor the
  requirement for future OS and chipset implementations and provide the
  vocabulary for regulatory references.

**Standards-body venue.** IETF Network Working Group (steward of RFC 7844)
for the cross-protocol privacy informational document. Wi-Fi Alliance Privacy
Sub-Group for the 802.11 side. Bluetooth SIG for the BD_ADDR assignment
recommendation. IEEE 802.11 Privacy Study Group for coordination with the
Wi-Fi Alliance.

**Open question.** The cross-chipset BD_ADDR / Wi-Fi MAC address-offset
correlation is asserted in §03 as a widely-observed implementation
characteristic, but no peer-reviewed primary source quantifying the offset
distribution across a representative sample of dual-radio chipset families
has been identified for this monograph. What is the empirical distribution of
the BD_ADDR-to-Wi-Fi-MAC address offset across major dual-radio chipset
vendors (Qualcomm, MediaTek, Broadcom, Nordic + companion Wi-Fi, Texas
Instruments), and what fraction of shipping consumer devices exhibit a fixed
or near-fixed offset? This measurement would convert the cross-protocol
linkage from an asserted risk to a quantified one.

---

## OQ-08 — Bluetooth Mesh Private Beacon adoption lacks an incentive mechanism

**Symptom.** Bluetooth Mesh 1.0 Secure Network Beacons include the Network
ID and IV Index in cleartext in every beacon frame, enabling any passive
receiver with a Bluetooth scanner to enumerate Mesh networks by their stable
Network ID and to track IV Update events that reveal network operational
history `[ref:bt-core-5-4]` Vol 3 Part S §3.8.6. Mesh Profile 1.1 introduced
Private Beacons as a replacement: the Network ID is replaced by a
pseudonymous authenticated random value that requires the Network Key to
interpret. A passive observer without the key sees only an opaque value that
changes with each beacon interval. Private Beacons are defined as mandatory
to support in Mesh Profile 1.1 but optional to use as the operational mode:
provisioners may configure nodes to continue transmitting Secure Network
Beacons for backward compatibility with Mesh 1.0 nodes.

**Root cause.** Mesh Profile 1.1 offers Private Beacons as a privacy
improvement but leaves the migration decision to provisioners. Any provisioner
managing a mixed Mesh 1.0 / 1.1 network must choose between backward
compatibility (Secure Network Beacons) and privacy (Private Beacons). The
spec defines no recommended migration window, no normative minimum for
Private Beacon adoption in new deployments, and no qualification requirement
that new Mesh QDID submissions default Private Beacons on in the absence of a
Mesh 1.0 node in the network.

**Why it has not been fixed.** The commercial smart-building market for
Bluetooth Mesh — the primary deployment context for Mesh networks — has a
large installed base of Mesh 1.0 devices (deployed from approximately 2017
onward). Provisioners managing these networks cannot enable Private Beacons
globally without either upgrading every node or running mixed-mode, which
the spec does not prohibit but also does not specify behavior for clearly.
Vendors of Mesh 1.1 devices have no certification pressure to default Private
Beacons on; the incentive to differentiate on privacy is weak in the
commercial building automation market.

**Proposed remediation.**

- Short-term: Vendors shipping new Mesh provisioners and gateways should
  default Private Beacons on for any network that does not contain a
  detected Mesh 1.0 node, and document the private/secure beacon mode in
  their product configuration guides.
- Medium-term: The Bluetooth SIG Mesh Working Group should add a normative
  requirement to the Mesh Profile specification that new QDID submissions
  for Mesh 1.1 provisioner nodes default Private Beacons on and explicitly
  document the user-facing procedure for switching modes.
- Long-term: Commercial building automation standards bodies (ASHRAE BACnet
  WG, ANSI/BICSI, ISO TC 205 Building Environment Design) that reference
  Bluetooth Mesh as a permissible transport for building IoT should include
  Private Beacon mode as a security posture requirement in their wireless
  transport clauses.

**Standards-body venue.** Bluetooth SIG Mesh Working Group for the profile
specification and QDID gate. ASHRAE BACnet WG for the building automation
standards cross-reference. ETSI TC CYBER for EN 303 645 coverage of Mesh
devices sold as consumer IoT products.

**Open question.** What fraction of active Bluetooth Mesh deployments as of
2025–2026 are using Private Beacons versus Secure Network Beacons? A passive
field measurement study sampling Mesh beacon traffic in commercial building
environments — distinguishing Private Beacon (opaque pseudonymous value) from
Secure Network Beacon (stable Network ID in cleartext) by frame structure —
would quantify the deployment gap and motivate a concrete adoption target for
the SIG Mesh WG recommendation.

---

## OQ-09 — Vendor-specific HCI extensions are an undocumented fingerprinting surface

**Symptom.** HCI OpGroup 0x3F (Vendor Specific) commands and HCI event
code 0xFF (vendor-specific events) provide a namespace for controller
manufacturers to implement features outside the Core specification
`[ref:bt-core-5-4]` Vol 2 Part E §5.4.1, §5.4.4. The presence, frequency,
and parameter patterns of these vendor extensions on an HCI sniff — or, where
they reach the air, in the ACAD (Additional Controller Advertising Data) field
of Extended Advertising PDUs — can fingerprint the controller manufacturer and
sometimes the firmware version without any explicit identity disclosure. The
`LL_VERSION_IND` exchange (Core 5.4 Vol 6 Part B §2.4.2 opcode 0x0F) also
carries a 16-bit Company Identifier and a 16-bit subversion, disclosing
vendor identity in the clear during connection setup. Neither the vendor HCI
extension namespace nor the `LL_VERSION_IND` Company ID field is required to
be disclosed to the SIG Qualification body in a cross-searchable, third-party
accessible format.

**Root cause.** The SIG Qualification process (QDID) records the product and
chipset identity for the purpose of determining which qualification tests to
apply. It does not catalog the vendor-specific HCI extension opcodes that the
qualified product exercises, nor does it associate the QDID with the Company
Identifier value carried in `LL_VERSION_IND`. The result is that a security
researcher or operator who observes a specific Company ID + subversion
combination in the wild cannot reliably map it to a QDID, a product model,
or a CVE exposure, without vendor-specific knowledge.

**Why it has not been fixed.** Vendor-specific HCI extensions are explicitly
intended to be proprietary: they provide manufacturers with a differentiation
mechanism for features not yet (or not intended to be) standardized. A
disclosure requirement conflicts with the proprietary nature of these
extensions. The Company ID disclosure through `LL_VERSION_IND` is a Core
spec-defined behavior; no revision has proposed making it optional or
pseudonymous, because it serves legitimate diagnostic and qualification
purposes.

**Proposed remediation.**

- Short-term: Vendors should document, at minimum, the Company ID to QDID
  to product-line mapping in a public advisory or product data sheet, so
  that operators can perform patch-state audits using the Company ID observed
  in passive `LL_VERSION_IND` captures.
- Medium-term: The SIG QDID database should be extended with a field that
  records the Company ID value carried in `LL_VERSION_IND` for each qualified
  product. This information is already known at qualification time; making it
  queryable in the QDID database enables the CVE-to-product mapping that
  currently requires manual vendor lookups.
- Long-term: The Core specification should introduce an optional
  pseudonymization mode for `LL_VERSION_IND` — allowing devices in
  privacy-sensitive roles to substitute a generic or rotating Company ID
  value — analogous to the RPA mechanism for device addresses. This is a
  Core revision item for a future SIG working group.

**Standards-body venue.** Bluetooth SIG Qualification Working Group for the
QDID database extension. Bluetooth SIG Controller Working Group for the
`LL_VERSION_IND` pseudonymization option. NIST NCCoE for reference
architecture guidance on BLE asset fingerprinting and patch-state audit using
publicly available over-the-air observables.

**Open question.** To what extent can an observer determine the chipset
manufacturer, firmware generation, and approximate CVE exposure from passively
observed `LL_VERSION_IND` Company ID + subversion values, combined with
Extended Advertising ACAD fields carrying vendor-specific data? A systematic
scan-and-classify study — correlating observed Company ID / subversion pairs
from a large population of advertising devices against the SIG's Assigned
Numbers Company ID registry `[ref:bt-assigned-numbers]` and against known
firmware version strings — would quantify this fingerprinting surface and
motivate the disclosure remediation above.

---

## OQ-10 — Encrypted Advertising Data deployment lacks a mandate for sensitive-use profiles

**Symptom.** Core 5.4 introduced Encrypted Advertising Data (EAD), defined
in Vol 3 Part C §11.9, which encrypts the AdvData payload carried in
ADV_IND and related PDUs so that passive observers without key material
observe only ciphertext `[ref:bt-core-5-4]`. EAD directly addresses the
payload-stable fingerprinting attack documented by Becker et al.
`[ref:becker2019ble]` and the identifier-persistence concerns for medical
and health-profile devices documented in §03 of this monograph. However, EAD
is an optional feature: no SIG profile specification for medical (Glucose
Profile, Continuous Glucose Monitor Profile, Blood Pressure Profile), hearing
aid (ASHA), or industrial (Mesh) use cases mandates EAD as a required
advertising-data protection mechanism. As of 2026, mainstream LE advertising
payloads — including those emitted by continuous glucose monitors, asset
beacons, and hearing aids — remain in cleartext regardless of Core 5.4
silicon availability.

**Root cause.** EAD requires pre-shared key material distributed out-of-band
between the advertiser and intended receivers. For one-to-one bonded
connections, this is structurally feasible: the key can be derived from the
LTK established during pairing. For broadcast use cases (beacons, health
monitoring, Auracast-adjacent applications) the key distribution problem is
more complex — a beacon that wants to be scannable by authorized observers
but opaque to all others must distribute the EAD key through a separate
channel (provisioning tool, companion app, NFC tap). This key-distribution
design cost explains the gap: profile working groups have not solved the
out-of-band key distribution problem for their specific use cases, so they
have not mandated EAD.

**Why it has not been fixed.** Profile working groups operate independently
of each other; there is no SIG-level mandate requiring privacy-analysis review
before a profile is approved, so the question of whether EAD should be
required is not systematically raised at the working-group level. The medical
profile working groups (Medical Devices WG) have historically focused on data
integrity and reliability, not on advertising-payload privacy. The hearing aid
profiles are co-developed with the FDA-adjacent context of accessibility
mandates, where interoperability concerns dominate.

**Proposed remediation.**

- Short-term: SIG profile document editors should add a Security and Privacy
  Considerations appendix to each profile revision, explicitly evaluating
  whether the profile's advertising payloads carry information that warrants
  EAD protection, and documenting the key-distribution mechanism if EAD is
  recommended.
- Medium-term: The SIG Medical Devices Working Group should mandate EAD for
  advertising payloads that carry health-profile service UUIDs (Glucose
  Profile UUID 0x1808, CGM Profile UUID 0x181F, Heart Rate UUID 0x180D) in
  the next profile revision cycle. FDA, as a co-regulator of Bluetooth-enabled
  medical devices, should request that the SIG Medical Devices WG include an
  EAD adoption timeline in its profile roadmap.
- Long-term: The SIG should produce a cross-profile EAD key-distribution
  reference architecture, analogous to the Mesh Key Refresh Procedure, that
  solves the out-of-band key distribution problem generically for
  point-to-multipoint advertising scenarios. This architecture document would
  unblock profile WGs from mandating EAD by removing the design burden from
  each WG independently.

**Standards-body venue.** Bluetooth SIG Medical Devices Working Group for
the medical-profile EAD mandate. FDA Center for Devices and Radiological
Health (CDRH) for the FDA-side request into the SIG WG roadmap. Bluetooth SIG
Generic Audio Working Group for the hearing-aid profile EAD assessment.
ETSI TC CYBER (EN 303 645) for the IoT consumer device advertising-data
protection requirement.

**Open question.** What is the engineering cost of adding EAD key distribution
to a representative constrained BLE SoC (for example, a CGM sensor node with
an ARM Cortex-M0+ and 256 KB flash) when the key is derived from the LTK of
an existing bonded connection? A published implementation study comparing
code-size overhead, pairing-latency impact, and power-budget impact of
EAD-enabled advertising versus cleartext advertising for medical-profile
device classes would provide the evidence needed for the SIG Medical Devices
WG to set a realistic compliance timeline.

---

## Standing items

The following three items recur across every protocol monograph in this
knowledge base and are restated here for the Bluetooth context. They are
cross-protocol systemic gaps, not Bluetooth-specific. When a protocol's
§09 addresses one of these items in its open-question entries (OQ-04, OQ-02,
and OQ-04 respectively for the three below), the cross-protocol dimension is
noted here at the standing-item level.

---

### Standing item A — Public, machine-readable defaults manifest

Every Bluetooth chipset and host-stack vendor ships a device with a specific
set of default values for the emission-control parameters enumerated in §04
of this monograph: discoverable mode, advertising interval, name inclusion,
address type, RPA rotation interval, LESC acceptance, and the rest. These
defaults determine the privacy and security posture of the device for the
majority of its deployed lifetime. Currently, these defaults are buried in
vendor datasheets, SDK documentation, and firmware configuration guides —
none of which is machine-readable, cross-vendor comparable, or linkable to
the SIG QDID entry for the product.

A public, machine-readable defaults manifest — analogous to a Software Bill
of Materials (SBOM) but for wireless emission-control defaults — would enable
operators to audit deployed-device posture at scale, regulators to compare
vendor compliance with stated best practices, and researchers to identify
systematic default gaps across device categories. This item is the Bluetooth
instantiation of a cross-protocol standing ask; the same format and regulatory
hook applies to Wi-Fi (IEEE 802.11 association defaults), cellular (3GPP
UE configuration defaults), and any other wireless protocol whose privacy
posture is determined at the time of manufacture.

The appropriate venue for defining the manifest schema is NIST NCCoE (for a
reference architecture) and ETSI TC CYBER (for a normative requirement in
EN 303 645 revision). The SIG should adopt the schema as a recommended QDID
submission artifact.

---

### Standing item B — Deprecation calendars with named milestones

The Bluetooth monograph documents two mechanisms that are deprecated in
practice but have no formal end-of-life date anchored to a calendar: LE
Legacy pairing (addressed in OQ-02) and the E0 stream cipher (Core 5.4 still
permits E0 for BR/EDR sessions that negotiate it, though it has been
cryptographically deprecated for over two decades `[ref:bt-core-5-4]` Vol 2
Part C §4.2). In both cases, the Core specification acknowledges the
deficiency but does not commit to a date after which conforming stacks may
reject the deprecated mechanism.

A deprecation calendar is a published schedule — attached to a Core revision
or a SIG errata notice — naming the specific version number (e.g., Core 7.0)
or calendar year (e.g., 2030) at which a conforming implementation may and
then must reject a deprecated pairing method or cipher. Deprecation calendars
give device manufacturers, integrators, and operators a planning horizon for
compatibility testing and fleet management.

This is a cross-protocol standing ask. IEEE 802.11 deprecated WEP in 2004
(802.11i) but did not prohibit it in the base standard for many years; the
Wi-Fi Alliance's WPA3 Transition Mode suffered similar timeline ambiguity.
3GPP deprecated A5/1 for GSM encryption on paper; the absence of a binding
calendar allowed the algorithm to remain in use long after its cryptographic
failure was public. Every protocol's §09 should include this standing item
until its governance body publishes a binding calendar for each known
deprecated mechanism.

The appropriate venue for the Bluetooth deprecation calendar is the Bluetooth
SIG Security Expert Group (SEG) and the Core specification editor. Regulatory
backing via FCC equipment authorization (prohibiting certification of new
devices that accept the deprecated mechanism after a named date) would provide
the binding enforcement hook.

---

### Standing item C — Privacy-impact disclosure parity with security considerations

Every major protocol standard reviewed in this knowledge base includes
a Security Considerations section. None routinely includes a Privacy
Considerations section that analyzes end-user privacy rather than protocol
security. Security Considerations asks: "Can an attacker compromise the
confidentiality, integrity, or availability of communications?" Privacy
Considerations asks: "Can a passive observer or correlating data broker
identify, track, or profile a user based on protocol emissions?"

These are distinct questions with distinct answers. A protocol can be
cryptographically strong (all traffic encrypted, authenticated, forward-secret)
while still emitting persistent identifiers in the clear at the advertising
layer that enable fine-grained location tracking — exactly the situation in
Bluetooth LE before RPA, and partially still the situation post-RPA due to
payload stability (OQ-01). The lack of a Privacy Considerations requirement
means that each successive Core revision can introduce new features — LE
Coded PHY's extended range, Extended Advertising's larger payload, Periodic
Advertising's stable sync handle, Direction Finding's centimeter-scale
location resolution — without a formal analysis of what new passive
surveillance capability each feature grants.

The IETF addressed this for Internet protocols with RFC 6973 (Privacy
Considerations for Internet Protocols) and the subsequent per-protocol privacy
review process. The Bluetooth SIG (OQ-04), IEEE 802.11, 3GPP, and every other
major wireless protocol standards body should adopt a comparable framework.
The ask is not that new features be prohibited if they have privacy
implications; the ask is that the implications be formally analyzed and
documented so that operators, regulators, and affected populations can make
informed decisions about deployment.

This standing item will appear in every protocol's §09 going forward. It is
resolved for a given protocol when its governing standards body has chartered
a privacy review function parallel to its security review function and has
published a Privacy Considerations section in its most recent specification
revision.
