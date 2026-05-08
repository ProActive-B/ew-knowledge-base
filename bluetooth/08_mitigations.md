# 8. Mitigations

Concrete recommendations organized by who can act on them. §05 cataloged
the attacks; §06 defined the defenses; §07 classified the failure modes.
This section turns that catalog into prescriptive guidance for specific
audiences: what vendors should build in, what integrators should not undo,
what operators must configure, what end-users can realistically do, what
regulators and standards bodies should mandate, and where advocacy
organizations can apply productive pressure. A cross-reference matrix at
the end maps each recommendation to the attack IDs and failure-mode classes
it addresses.

One framing note before the role sections: the threat catalog contains
both implementation bugs and architectural design choices, and the fix
responsibility differs between them. Class 1 and Class 3 vulnerabilities
(§07 — controller-firmware parsers and host-stack memory safety) sit with
vendors and integrators who can ship patched code. Class 2 vulnerabilities
(§07 — pairing-protocol design flaws) require a standards-body errata
before vendors can implement a fix. Class 4 (identifier-rotation
inadequacy) and Class 5 (connection-state injection) are architectural
properties where operator policy and ecosystem-level mandate do more than
any single vendor action. Class 6 (tracking-by-design) requires a
combination of ecosystem coordination, operator policy, and advocacy — no
single actor controls the outcome. Readers responsible for a specific
attack should consult the class assignment in §07 to locate the most
effective lever.

---

## Vendor

What chipset and firmware vendors should build in, before an integrator or
operator gets the device.

**Deploy memory-safe parser languages or formal verification for controller
firmware — particularly LMP and BLE LL PDU parsers.** The BrakTooth
`[ref:garbelini2021braktooth]` and SweynTooth `[ref:garbelini2020sweyntooth]`
disclosures demonstrated that commodity open-source fuzz campaigns found
critical bugs — including heap overwrites enabling arbitrary code execution
(CVE-2021-28139, CVSS 8.4) — within days of being run against physical
hardware. The bugs had been present across years of shipped production
firmware. The structural cause is that LMP and LL parsers are implemented
in C with no memory-safe boundary between the radio-facing input path and
the chip's privileged execution context. Rewriting these parsers in a
memory-safe language (Rust is the production-viable candidate for constrained
embedded targets), or applying formal verification to the PDU state machines,
is the structural fix. **Why:** Addresses Class 1 (§07) failure modes.
**Cost:** High — requires engineering investment and qualification testing
re-run. **Standards-body hook:** Bluetooth SIG QDID qualification program
does not currently require any memory-safety attestation; a future
certification gate requiring a signed fuzz-coverage report or language-safety
attestation would create the economic incentive.
`[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`
`[ref:seri2017blueborne]`

**Integrate active fuzz testing against physical radio targets as a
mandatory quality gate before certification.** The BrakTooth paper showed
that a single engineer with commodity Nordic Semiconductor nRF52 hardware
and an open-source fuzzer reproduced failures across 13 vendor SoCs
simultaneously — implying those vendors had never run equivalent campaigns.
The fix is not a tool problem (the tools exist) but a process problem: fuzz
testing against the physical LMP and LL PDU surfaces — including the full
opcode space, extended opcodes, and state-machine violation sequences — must
be a blocking gate for firmware releases and for SIG qualification submission.
**Why:** Closes the fuzz-coverage gap identified in Class 1 (§07); the same
structural gap existed in the host-stack context for BlueBorne. **Cost:**
Medium — the tooling is available; the integration cost is process and time.
**Standards-body hook:** Bluetooth SIG QDID qualification process (SIG
member engineers maintain the qualification test specification); adding a
required "protocol-level fuzz summary" artifact to the QDID submission would
institutionalize this without requiring a Core revision.
`[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`

**Publish a CVE-to-patch SLA and maintain a public advisory index.** The
gap between "CVE published" and "firmware available" is unregulated. For
Class 2 (spec-design) vulnerabilities, the SIG's coordinated errata process
has been reasonably fast (KNOB `[ref:antonioli2019knob]`, BIAS
`[ref:antonioli2020bias]`, and BLUFFS `[ref:antonioli2023bluffs]` all had
same-day errata coordinated with researchers). But vendor firmware
incorporating the errata reaches devices months to years later, and
embedded IoT platforms with proprietary host stacks have had inconsistent
uptake across all three errata. A vendor who commits to a publicly
enumerated timeline — CVE public disclosure → firmware build available
within N days, update deployed to X% of supported devices within Y days —
creates an auditable accountability surface. **Why:** Addresses Class 2
patch-deployment velocity gap; also accelerates Class 1 and Class 3 fix
delivery. **Cost:** Low (process and communication commitment; zero code
change). **Standards-body hook:** FCC device certification rules do not
currently require patch-cadence disclosures for Bluetooth-emitting devices;
see the Regulator section below.
`[ref:antonioli2019knob]` `[ref:antonioli2020bias]` `[ref:antonioli2023bluffs]`

**Implement constant-time comparison in SMP and LMP key-derivation paths.**
Side-channel attacks against cryptographic implementations in Bluetooth
controllers and host stacks are not the focus of this monograph (hardware
attacks are out of scope per §01), but non-constant-time comparison
primitives in software-implemented key-derivation paths (particularly the
LTK confirmation check in SMP and the authentication response computation
in LMP) expose timing oracles that a local or close-proximity attacker can
exploit even without full hardware access. Memory-safe language adoption
(Rust's constant-time crates) and audited cryptographic library use resolve
this. **Why:** Reduces the attack surface for future pairing-protocol attacks
beyond the three (KNOB / BIAS / BLUFFS) already cataloged. **Cost:** Low —
algorithmic change, no hardware modification. **Standards-body hook:** SIG
has no specific guidance on constant-time implementations; a normative note
in the SMP chapter of a future Core revision would anchor this requirement.

**Enable LE Channel Selection Algorithm 2 (CSA#2) by default on all new
firmware, and retire CSA1 where not required by backward compatibility.**
The InjectaBLE attack `[ref:cayre2021injectable]` demonstrates that an
observer who captures a `CONNECT_IND` can compute the subsequent CSA1 hop
sequence and inject counterfeit PDUs into established connection events.
CSA2, introduced in Core 5.0, uses a more complex channel-selection
function that reduces hop predictability for an observer who does not have
the Access Address and connection parameters from `CONNECT_IND`. CSA2 is
not a complete mitigation (parameters are still transmitted in the clear in
`CONNECT_IND` and thus still capturable), but it raises the bar for
injection by removing the trivial deterministic hop path. Vendors who
default to CSA1 for backward-compatibility reasons should audit whether
their target device population actually requires CSA1 peers. **Why:**
Addresses Class 5 (§07) — connection-state injection surface. **Cost:**
Low — firmware configuration change. **Standards-body hook:** Core 5.4
supports CSA2; the SIG qualification test specification should require
CSA2 as the default-on behavior for new QDID submissions.
`[ref:cayre2021injectable]` `[ref:bt-core-5-4]`

**Enable LE Privacy 1.2 with Resolvable Private Address rotation at a
maximum interval shorter than the current spec default of 900 seconds.**
Becker et al. demonstrated that a 15-minute rotation interval (900 s — the
Core spec's recommended maximum) is long enough for an observer to
accumulate significant trajectory data across rotation boundaries, and that
payload cross-correlation tracks the device independently of the address
anyway `[ref:becker2019ble]`. The address rotation interval alone does not
fix the payload correlation vector (see the payload discipline recommendation
below), but shortening it from 900 s to, for instance, 180 s reduces the
observation window per stable-address epoch. **Why:** Addresses Class 4
(§07) — identifier-rotation inadequacy. **Cost:** Low (configuration
parameter change). **Standards-body hook:** Core 5.4 recommends ≤ 15
minutes (§10.7.2.2) `[ref:bt-core-5-4]`; a future revision reducing the
normative ceiling to 3 minutes would create a specification-level anchor.
`[ref:becker2019ble]`

**Rotate advertising payload elements — Local Name, Manufacturer Specific
Data, TX Power Level, and Service UUID lists — concurrently with each RPA
rotation.** Becker et al. established that an observer who holds the
advertising payload fingerprint across address changes can re-identify the
device regardless of how frequently the RPA rotates `[ref:becker2019ble]`.
The defense `payload-rotation-concurrent-with-rpa` (§06) is the countermeasure;
it requires the host application to re-generate advertising data at each RPA
rotation boundary. Modern mobile OS platforms (iOS 14+, Android 12+) do
this for system-level advertising; the gap is in device-manufacturer
software — CGMs, beacons, IoT sensors — that sets advertising data once at
boot and never refreshes it. **Why:** Addresses Class 4 (§07) — identifier
rotation inadequacy by design; direct response to the Becker et al. attack.
**Cost:** Medium — requires application-layer advertising-data management
architecture to tie payload refreshes to address rotations. **Standards-body
hook:** No normative mandate in Core 5.4; a best-practice note in the Privacy
Considerations section of the GATT Profile specification or a SIG developer
guidance document would provide a normative anchor without a Core revision.
`[ref:becker2019ble]` `[ref:bt-core-5-4]`

**Enable Encrypted Advertising Data (EAD, Core 5.4) as the default for
sensitive profile advertising.** EAD (Core 5.4 Vol 3 Part C §11.9) encrypts
the AdvData payload so that passive observers without key material see only
ciphertext `[ref:bt-core-5-4]`. This directly removes the stable cleartext
AD structures that enable cross-rotation payload correlation. Adoption
requires both chipset support (Core 5.4 silicon) and OS API exposure; as of
2026 both are minimal in shipping products. Vendors building new hardware
should target Core 5.4 EAD capability and document which profiles support it.
**Why:** Addresses Class 4 (§07); the protocol-level answer to
`rpa-cross-payload-correlation`. **Cost:** Medium (requires Core 5.4
silicon; key-distribution design for broadcast use cases). **Standards-body
hook:** Core 5.4 defines EAD as optional; a future SIG profile specification
for sensitive-use cases (medical, industrial) mandating EAD would create
the incentive for device manufacturers.

**Implement Mesh Private Beacon mode by default in new Bluetooth Mesh
deployments.** Bluetooth Mesh 1.0 Secure Network Beacons include the Network
ID and the IV Index in cleartext, enabling passive observers to fingerprint
and track Mesh network membership across the operational area. Mesh 1.1
Private Beacons replace the cleartext Network ID with an authenticated random
value that requires the Network Key to interpret. Vendors shipping Mesh
firmware should default to Private Beacons on new provisioned networks.
**Why:** Reduces the Mesh network-fingerprinting exposure documented in §03
(`mesh-network-id` identifier). **Cost:** Low (protocol parameter default).
**Standards-body hook:** Mesh Profile 1.1 defines Private Beacons; a SIG
qualification requirement for new Mesh QDID submissions to default Private
Beacons on would institutionalize this.

**Disclose chipset firmware version and base hardware identifier to the
Bluetooth SIG qualification body in a cross-searchable format.** The
BrakTooth disclosure `[ref:garbelini2021braktooth]` affected 13 vendors'
chipsets simultaneously for similar LMP parser patterns. A cross-vendor
CVE-to-QDID lookup would allow an operator who knows a device's QDID to
identify whether that chipset has an open CVE — currently this mapping is
manual and opaque. **Why:** Enables the operator-side patch-state audit that
the `BT-PERSISTENT-NAMED-IN-SL1` detection rule requires for meaningful risk
triage. **Cost:** Low (administrative disclosure). **Standards-body hook:**
SIG QDID database is the natural home for this.

**Summary for vendors.** The hardest item is the memory-safe firmware
rewrite: it is architecturally necessary but requires re-qualification of
the entire stack and has no short-term business forcing function without a
certification mandate. The most consequential short-term action is enabling
mandatory fuzz testing before QDID submission, because it would intercept
the BrakTooth / SweynTooth class of bug before it reaches production hardware.

---

## Integrator

What system integrators — OEMs, ODMs, and product teams that purchase
chipsets or reference designs and embed them in products — should do that
vendors cannot do for them.

**Do not ship products with Bluetooth radio enabled by default when the use
case permits a disabled-by-default posture.** The `enforce-bt-enable-on-demand`
defense (§06) is the only control that prevents BlueBorne-class attacks
`[ref:seri2017blueborne]` against a device that is not actively using
Bluetooth. BlueBorne requires no user interaction and no discoverable mode;
the only reliable protection is a radio that is not listening. Integrators
who build products where Bluetooth is used only for initial provisioning,
firmware update, or explicit user pairing should ship with radio-off-by-default
and require a deliberate user action to enable it. **Why:** Addresses Class 1
and Class 3 failure modes (§07) by eliminating the radio-facing attack
surface. **Cost:** Low (firmware configuration; UX change). **Standards-body
hook:** No mandate; an ETSI EN 303 645 future revision could require this
for IoT consumer devices.

**Do not downgrade LE Secure Connections (LESC) to Legacy pairing for
backward-compatibility reasons without an explicit, documented user opt-in.**
The `ble-legacy-tk-recovery` attack `[ref:ryan2013ble]` demonstrates offline
passive brute-force of the LE Legacy Temporary Key from any captured pairing
exchange. LESC (`prefer-lesc-pairing`, §06) closes this definitively. An
integrator who disables LESC negotiation to support older peer devices — or
who ships firmware with the SC bit cleared in `AuthReq` — silently
re-exposes every pairing to TK brute-force. **Why:** Addresses `ble-legacy-tk-recovery`; the Class 2 (§07) design of Legacy pairing is the structural root
cause. **Cost:** Medium (may exclude older peripheral devices; interoperability
testing required). **Standards-body hook:** Core 5.4 Vol 3 Part H §3.5.1
defines the negotiation path; a SIG best-practice guideline specifying that
integrators must document their SC-fallback policy would create an audit
surface.
`[ref:ryan2013ble]`

**Do not ship products with friendly names that contain serial numbers, model
identifiers, or customer-organization strings.** Names like
`CPAP-SN284321-PatientID` or `CORP-LAPTOP-JSMITH` in the `le-local-name` or
`bd-friendly-name` advertising fields are persistent, cross-rotation
stable identifiers that the Becker et al. correlation attack
`[ref:becker2019ble]` can exploit against RPA rotation. They also represent
a direct out-of-band information leak visible to any passive BLE scanner
(operational rule `BT-CUSTOMER-NAME` fires on exactly this pattern). Ship
devices with generic product-class names (`RespirationMonitor` rather than
`ResMed-SN-284321`) and provide an out-of-band API (provisioning tool,
companion app, NFC tap) for the operator to assign a context-appropriate
name during deployment. **Why:** Addresses Class 4 (§07) — identifier-rotation
inadequacy by design; directly closes the payload-stability correlation
surface and the customer-name leakage surface. **Cost:** Low (firmware
string configuration). **Standards-body hook:** ETSI EN 303 645 §5.1
("no unnecessary data shall be transmitted") provides an existing normative
basis; integrators should cite it in their threat model.

**Include unwanted-tracker detection (DULT-compliant `[ref:dult-spec-2024]`)
on every platform device capable of running it.** The AirTag stalking problem
`[ref:heinrich2022airguard]` showed that non-consensual tracking requires the
victim to have software capable of detecting the tracker's BLE advertising
profile. Apple and Google's AirGuard cross-platform detection mechanism
`[ref:heinrich2022airguard]` and the Bluetooth SIG DULT specification
`[ref:dult-spec-2024]` define the detection protocol; platforms capable of
running it — smartphones, tablets, embedded Linux devices with BLE scanning —
should include it. **Why:** Addresses Class 6 (§07) — tracking-by-design;
provides the user-facing detection channel. **Cost:** Low (DULT is an open
specification; integration into a BLE scan stack is modest engineering).
**Standards-body hook:** DULT specification formally adopted 2024; FAA/DOT
DULT mandate trajectory is active (see Regulator section).
`[ref:dult-spec-2024]` `[ref:heinrich2022airguard]`

**Establish patch-update SLAs as a contractual term in OEM component
agreements.** An integrator who ships a product built on a third-party BT
chipset inherits the chipset vendor's CVE exposure. Without a contractual
obligation for the chipset vendor to deliver firmware patches within a defined
window and to maintain that obligation for the product's serviceable lifetime,
the integrator has no path to patch delivery after the BrakTooth or SweynTooth
model of coordinated multi-vendor disclosure. SLA terms should cover: patch
delivery timeframe from CVE public disclosure, minimum supported-firmware
lifetime, and CVE notification obligation. **Why:** Addresses the Class 1 and
Class 2 (§07) patch-deployment velocity gap. **Cost:** Medium (contractual
negotiation; upstream vendor acceptance required). **Standards-body hook:**
No current mandate; FTC guidance on IoT security ("Start with Security," 2015)
recommends patch-lifecycle planning as a software-provider obligation.

**Restrict vendor-specific HCI extensions in production firmware where possible.**
Vendor-specific HCI commands (0xFC prefix) provide diagnostic and calibration
access that is appropriate for factory test environments but represents an
attack surface in production: a host-side application or a USB/UART-attached
attacker who reaches the HCI interface can send vendor extensions that bypass
the security constraints enforced by the standard HCI command set. Production
firmware builds should either disable the vendor extension namespace entirely
or enumerate the specific extensions required for production operation and
reject all others. **Why:** Reduces host-side attack surface; relevant to
`hci-access-control` defense (§06). **Cost:** Medium (requires factory/production
firmware split; testing overhead). **Standards-body hook:** HCI access control
is OS-managed; the integrator-side control is firmware build configuration.

**Do not allow trivially predictable BD_ADDR / Wi-Fi MAC address relationships
across dual-radio chipsets.** §03 (`bd-addr` identifier) documents the
observed implementation characteristic that many dual-radio chipsets assign
BD_ADDR and Wi-Fi MAC from the same OUI block with a small fixed offset
between the last bytes. This enables cross-protocol correlation — a passive
observer who captures the BD_ADDR from a Bluetooth inquiry response can infer
the device's Wi-Fi MAC and correlate it against Wi-Fi scan observations.
Integrators should require from chipset vendors a documented, non-trivially-
predictable address assignment policy for dual-radio devices, or adopt
platform-level MAC randomization that breaks the offset linkage. **Why:**
Closes the cross-protocol correlation surface documented in `bd-addr`
linkability (§03). **Cost:** Low (vendor contractual requirement; platform
configuration). **Standards-body hook:** RFC 7844 `[ref:rfc7844]` addresses
DHCP anonymity profiles; no equivalent for BT/Wi-Fi address correlation exists;
this is a gap for the IETF or SIG to address.

**Include a privacy-impact disclosure section on data sheets that is parallel
to security-considerations sections.** Any device that emits persistent
Bluetooth identifiers — permanent BD_ADDR, stable advertising name, static
manufacturer data — should document this in its product data sheet,
alongside the existing power, range, and regulatory certifications. The
disclosure should name which identifiers are permanent, which rotate, and
over what schedule. **Why:** Provides operators with the information needed
to make meaningful deployment decisions, particularly in regulated contexts
(medical, industrial, government) where identifier persistence is a
compliance concern. **Cost:** Low (documentation). **Standards-body hook:**
ETSI EN 303 645 §5.1 requires a data-minimization posture; a data-sheet
disclosure requirement would be complementary.

**Summary for integrators.** The hardest item is refusing to downgrade
LESC for backward compatibility, because it creates real interoperability
pressure from the installed base of legacy BLE peripherals. The most
consequential item is shipping with Bluetooth disabled by default, because
it closes the entire Class 1 / Class 3 remotely-exploitable pre-pairing
attack surface — no firmware audit, no patch dependency, just a radio that
is off.

---

## Operator

What fleet operators, IT security teams, and institutional security functions
should do regardless of what the device or vendor enables.

**Enforce a Bluetooth-off-when-not-needed policy as the baseline posture.**
This is the only fully effective control against BlueBorne-class attacks
`[ref:seri2017blueborne]`: the attack requires Bluetooth enabled; it requires
no discoverable mode and no user interaction; no filtering or monitoring
layer can substitute for a radio that is off. The policy should apply to
managed endpoints (laptops, tablets, mobile devices via MDM profile) and to
fixed-location devices (conference cameras, kiosks, IoT sensors) where
Bluetooth is used only during provisioning. **Why:** Addresses Class 1 and
Class 3 (§07) — pre-pairing parser attacks against devices in radio range.
**Cost:** Low-to-medium (MDM policy configuration; may require operational
procedure changes for devices where BT is convenience-only). **Standards-body
hook:** NIST SP 800-187 addresses LTE security; no equivalent Bluetooth
policy guidance document exists — see the Regulator section for a
recommended NIST publication gap.

**Maintain an asset-register inventory of all persistent Bluetooth emitters
in the protected envelope (SL1).** Persistent named devices in the inner
security perimeter are the primary anomaly-detection surface: an unrecognized
persistent emitter indicates either an unapproved device or a rogue emitter.
A persistent-named-device detection rule (cataloged here as
`BT-PERSISTENT-NAMED-IN-SL1`) is one operational realization of this
defense; the underlying requirement is a maintained register against which
observations can be compared. The register should
include BD_ADDR or LE address (for public/random-static devices), device
class, last verified patch state, and responsible owner. **Why:** Enables
detection of BIAS-class impersonation `[ref:antonioli2020bias]` (unexpected
BD_ADDR in range) and BrakTooth-targeted devices (unknown emitters in the
trusted zone). **Cost:** Medium (initial enumeration; ongoing maintenance).
**Standards-body hook:** PE-20 physical asset inventory controls under NIST
SP 800-53 r5.2 apply here; Bluetooth emitters should be explicitly in scope.

**Enforce quarterly re-pairing discipline across the bonded-device
population.** Long-lived bonds accumulate risk over time: a link key that
was generated before the KNOB `[ref:antonioli2019knob]` or BIAS
`[ref:antonioli2020bias]` errata were applied may have been established under
weaker security guarantees. Periodic forced re-pairing, combined with a
device firmware audit at the time of re-pairing, ensures that each bond was
established with the current best-available security posture. The re-pairing
schedule also disrupts any persistent RPA-rotation correlation attack
`[ref:becker2019ble]` by breaking the long-lived IRK-based tracking chain.
**Why:** Addresses Class 2 (§07) legacy-bond persistence; partially addresses
Class 4 identifier-rotation. **Cost:** Medium (operational procedure; user
impact from re-pairing events). **Standards-body hook:** No specific control
in SP 800-53 r5.2 covers Bluetooth bond lifecycle; the closest applicable
control is SC-8 (Transmission Confidentiality and Integrity) applied to the
Bluetooth link.

**Apply a Faraday treatment to high-sensitivity meeting spaces where
Bluetooth should not be in operation.** Signal-blocking enclosures or
shielding applied to conference rooms, executive meeting spaces, and
sensitive-discussion areas prevent both passive collection from outside
the envelope and active attacks from rogue transmitters brought into the
space. Faraday treatment does not replace device-level controls but
provides defense-in-depth against Class 5 (InjectaBLE `[ref:cayre2021injectable]`)
and Class 1 (pre-pairing parser) attacks where the attacker must be in radio
range. **Why:** Physical-layer defense; effective against all RF-range-
dependent attacks simultaneously. **Cost:** High (construction or retrofit).
**Standards-body hook:** SC-8 (Transmission Confidentiality); PE-19
(Information Leakage) under NIST SP 800-53 r5.2.

**Track patch-deployment SLAs against the vendor's published patch calendar
(operator side).** Publishing a CVE advisory is necessary but not sufficient;
the operator must have a process to verify that managed devices have received
the patch within the committed window and to escalate unpatched devices to a
compensating control. For BR/EDR devices that received KNOB `[ref:antonioli2019knob]`
and BIAS `[ref:antonioli2020bias]` errata-based patches, verify by checking
the firmware version string against the vendor's advisory. For embedded BLE
devices (medical, IoT), firmware audit may require physical access. **Why:**
Addresses the Class 2 patch-deployment gap documented in §07 — errata
existence does not equal deployed protection. **Cost:** Medium (process and
tooling). **Standards-body hook:** CM-8 (Information System Component
Inventory) and SI-2 (Flaw Remediation) under NIST SP 800-53 r5.2.

**Deploy TSCM-grade BLE scanning for rogue-emitter detection in the protected
envelope.** Technical Surveillance Counter-Measures scanning using a calibrated
BLE monitor on channels 37/38/39 — correlating against the maintained asset
register — detects: persistent unknown emitters (operational rule
`BT-PERSISTENT-NAMED-IN-SL1`), persistent random addresses that should be
rotating (rule `BT-PERSISTENT-RANDOM-IN-SL1`), tracker-class advertising
profiles (rule `BT-TRACKER-NAME`), and medical-device class advertisements
that reveal occupant health information (rule `BT-MEDICAL-DEVICE`). Scanning
should be scheduled in addition to continuous passive monitoring because some
Class 5 and Class 6 attacks produce transient signatures. **Why:** Provides
the detection complement to access control; enables the operational
detection rule set referenced throughout this section. **Cost:** Medium
(tooling and expertise; lower where a maintained rule library is available).
**Standards-body hook:**
`tscm-ble-scanning` defense (§06); SC-43 (Usage Restrictions) applies to
medical-device RF in the protected envelope.

**Segment BLE medical devices onto a dedicated network zone with physical
access controls and link-layer encryption enforcement.** Medical devices such
as CGMs, hearing aids, infusion pumps, and CPAP units typically use LE Legacy
pairing (no LESC support on constrained SoCs) and — on SweynTooth-affected
chipsets — may be vulnerable to BLE LL pre-pairing DoS attacks
`[ref:garbelini2020sweyntooth]`. The `segment-ble-medical-devices` defense
(§06) places these devices in an RF-isolated zone where the population of
potential BLE peers is controlled. Network-level controls (separate AP
association, dedicated VLAN for BLE gateways) are complementary. **Why:**
Addresses Class 1 (§07) BLE parser attacks against SweynTooth-affected chipsets;
also limits the blast radius of a successful exploit. **Cost:** Medium
(network architecture; policy). **Standards-body hook:** SC-43 (Usage
Restrictions, information technology devices); HIPAA Security Rule §164.312
for covered devices.
`[ref:garbelini2020sweyntooth]`

**Restrict vendor-specific HCI extensions via MDM where platform-level APIs
exist to configure this.** Apple iOS Configuration Profiles and Android
Enterprise allow restriction of Bluetooth-related capabilities at the
device-management layer. Where a platform exposes an API to restrict which
Bluetooth profiles a managed device may use, operators should apply a
profile-allowlist policy that prohibits profiles not required for the
device's function. This reduces the available attack surface for
BleedingTooth-class `[ref:nguyen2020bleedingtooth]` host-stack exploits
that arrive via extended profile connections. **Why:** Addresses Class 3
(§07) — host-stack memory-safety bugs are reachable via profile connections
that an allowlist prevents. **Cost:** Low (MDM configuration).
**Standards-body hook:** CM-7 (Least Functionality) under NIST SP 800-53 r5.2.

**Maintain a policy-defined approved-device list for Bluetooth pairing.**
A host-side filtering policy that restricts pairing to devices on an
approved-device register closes the BIAS-class impersonation surface
`[ref:antonioli2020bias]`: an attacker who spoofs a victim's BD_ADDR still
cannot complete an authenticated session if the policy requires devices to
be on the register with a verified firmware version. On mobile platforms,
MDM policies can restrict pairing to a managed list. On Linux hosts, BlueZ
exposes a plugin interface for policy enforcement. **Why:** Addresses Class 2
(§07) — impersonation attacks require a trusting peer; a non-trusting policy
breaks the precondition. **Cost:** Medium (device onboarding process).
**Standards-body hook:** CM-7 (Least Functionality); also PE-20 (Access
Control for Output Devices).

**Summary for operators.** The hardest item is the Faraday treatment for
sensitive spaces — high cost, permanent construction, and operationally
disruptive. The most consequential readily-deployable control is the
Bluetooth-off-when-not-needed MDM policy, which is a configuration change
that eliminates the pre-pairing attack surface at scale with low operational
burden and no hardware expenditure.

---

## End-user

What an individual user can do, with realistic assumptions about technical
capability and time investment.

**Turn Bluetooth off when not actively using it.** This is the single most
effective action available to a non-technical user. BlueBorne
`[ref:seri2017blueborne]` requires Bluetooth enabled; it does not require
discoverable mode or any user action; turning the radio off closes the attack
surface entirely. On iOS, Control Center's Bluetooth toggle reliably disables
the radio; Android's Quick Settings panel does the same. **Why:** Eliminates
the Class 1 and Class 3 (§07) pre-pairing attack window. **Cost:** Very low
(user action, seconds per day). **Note:** "Discoverable off" is not sufficient;
non-discoverable mode does not protect against BlueBorne (see §05 `blueborne`
preconditions — BD_ADDR is not required from discovery; it can be inferred
from OUI ranges or prior passive observation). `[ref:seri2017blueborne]`

**Apply OS security updates as soon as they are offered.** Host-stack
vulnerabilities (Class 3, §07) — BlueBorne, BleedingTooth — are fixed by OS
patches, not by Bluetooth settings. A user who delays patch installation
remains vulnerable regardless of their pairing or discovery settings. Android
monthly security bulletins, iOS rapid-security-response updates, and Linux
kernel backport packages are the delivery mechanisms. **Why:** Addresses Class 3
(§07); the only user-level action that closes BlueBorne and BleedingTooth.
**Cost:** Very low (accept OS update prompt). **Note:** Embedded devices such
as smart home sensors and older Android phones that no longer receive OS
updates cannot be patched; the end-user's option for those is to disable
Bluetooth on the device or retire it.

**Use cross-platform unwanted-tracker detection — AirGuard on Android or the
built-in tracker detection on iOS.** The AirGuard application
`[ref:heinrich2022airguard]` implements cross-platform detection of BLE-based
location trackers including AirTags and compatible accessories. Apple's iOS
14+ and Android 6+ both include some form of native unknown-tracker
notification; AirGuard adds cross-vendor detection. Running one of these
tools provides the user-side detection channel for AirTag stalking (Class 6,
§07). **Why:** Addresses `airtag-stalking`; DULT `[ref:dult-spec-2024]`
formalizes the detection protocol that these tools implement. **Cost:** Very
low (free app; background scan). `[ref:heinrich2022airguard]`
`[ref:dult-spec-2024]`

**Do not accept pairing requests from unknown or unexpected devices.** LE
Legacy pairing Just Works (NoInputNoOutput IO capability) completes without
any user confirmation; an attacker in radio range can initiate pairing, and
on an unpatched device complete a credential-less session. A user who declines
unexpected pairing dialogs — or uses a device where pairing requires a physical
button press on the peripheral — reduces the attack surface for both
legacy-TK brute-force `[ref:ryan2013ble]` and BIAS-class impersonation
`[ref:antonioli2020bias]`. **Why:** Reduces Class 2 (§07) pairing-initiated
attack surface. **Cost:** Very low (attention to pairing dialogs).

**Periodically un-pair stale bonds from the device list (Settings → Bluetooth
→ Forget Device).** Stale bonds represent accumulated attack surface: a
device that was paired years ago may have been disposed of and its BD_ADDR
is now available to an attacker. Periodic bond cleanup removes those handles.
Additionally, for BIAS `[ref:antonioli2020bias]`, the attack requires that a
bonded peer exist and accept a connection from the impersonated BD_ADDR — no
bond, no attack. **Why:** Addresses Class 2 (§07) — removes the standing
prerequisites for BIAS-class attacks. **Cost:** Low (minutes annually).

**Choose Bluetooth friendly names that do not disclose personal information.**
Names like `John Smith's AirPods`, `JSMITH-LAPTOP`, or `Dr-Smith-iPhone`
appear in the `bd-friendly-name` or `le-local-name` advertising field (§03)
and are readable by any passive BLE scanner without pairing. In sensitive
contexts — medical facilities, government buildings, conference rooms — a
nearby scanner will collect these names alongside signal strength data
sufficient for room-level presence detection. Generic names (`Headphones`,
`Laptop`) provide no tracking value. **Why:** Directly reduces `bd-friendly-name` / `le-local-name` identifier leakage documented in §03; operational
rule `BT-CUSTOMER-NAME` and `BT-PERSISTENT-NAMED-IN-SL1` detect exactly this
pattern. **Cost:** Very low (one-time settings change).

**For sensitive contexts — medical appointments, privileged client meetings,
counterintelligence-sensitive discussions — turn Bluetooth off entirely
rather than relying on non-discoverable mode.** Non-discoverable mode prevents
inquiry responses but does not prevent: (a) connection attempts from a peer
that already knows the BD_ADDR; (b) BlueBorne-class attacks that do not
require discovery. In a context where Bluetooth use is not required, the
radio should be off. **Why:** Addresses the BlueBorne `[ref:seri2017blueborne]`
precondition gap; non-discoverable mode is a frequently misunderstood partial
control. **Cost:** Very low.

**Summary for end-users.** The most impactful habit is keeping Bluetooth
off when not in use — it costs a few seconds and eliminates the pre-pairing
attack surface entirely. OS update application is second because it closes
host-stack vulnerabilities that the off-switch cannot reach once the radio
is on. Tracker detection apps are strongly recommended for any user in a
personal-safety-sensitive context.

---

## Regulator / standards body

What NIST, FCC, FAA, Bluetooth SIG, ETSI, IETF, IEEE, FTC, and analogous
bodies could mandate or recommend. This section carries the most leverage
because any action here propagates across all vendors, integrators, operators,
and users simultaneously.

**Bluetooth SIG: add mandatory protocol-level fuzz testing as a QDID
qualification gate.** The BrakTooth `[ref:garbelini2021braktooth]` and
SweynTooth `[ref:garbelini2020sweyntooth]` families established that the SIG's
qualification process validates interoperability but not security. Adding a
required artifact to the QDID submission — a signed fuzz-test summary covering
the LMP opcode space (all 64 base opcodes + extended opcode space) and the BLE
LL PDU type space (all 17 control PDUs + 64 extended opcodes) — would create
an economic incentive for every new chipset to have been fuzz-tested before
market entry. The SIG Test Specification Technical Program (TSPC) is the
vehicle; the SIG Board's Security Expert Group is the authoring body. **Which
body:** Bluetooth SIG. **Document type:** QDID qualification requirement;
no public comment period required (SIG governance). **Status:** Not active as
of 2026-05-07; this recommendation is raised in §09 (Open Questions).
`[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`

**Bluetooth SIG: establish a published deprecation calendar for LE Legacy
pairing with a mandatory end-date.** LE Legacy pairing has been known to
be brute-force-recoverable from passive capture since 2013 `[ref:ryan2013ble]`.
LESC has been available since Core 4.2 (2014). The SIG has not set a
formal deprecation date. A published schedule — announcing that new QDID
submissions after a future date must not assert Legacy-pairing capability,
or at minimum must default LESC where both devices support it — would give
the market a defined migration window. The SIG QDID TSPC and the Core
specification Privacy Considerations chapter are the vehicles. **Which body:**
Bluetooth SIG. **Document type:** Normative deprecation schedule; QDID
requirement. **Status:** No public commitment as of 2026-05-07.
`[ref:ryan2013ble]` `[ref:bt-core-5-4]`

**Bluetooth SIG: require mandatory MITM protection when both pairing peers
claim IO capabilities that enable it.** The Just Works association model
(NoInputNoOutput IO capability on either side) provides no MITM protection
and no user confirmation of the pairing exchange. A device with a display
that deliberately declares NoInputNoOutput in order to bypass the passkey
confirmation UX is downgrading its security class. The SIG should require
that a device declaring IO capabilities that enable Numeric Comparison or
Passkey Entry must use those capabilities in every pairing — the association
model cannot be downgraded below what the declared IO capability would permit.
**Which body:** Bluetooth SIG. **Document type:** Core specification normative
requirement (future revision). **Status:** Not addressed in Core 5.4.
`[ref:bt-core-5-4]`

**NIST: publish SP-800-series guidance specifically on Bluetooth privacy
controls.** NIST SP 800-187 covers LTE; SP 800-153 covers WLAN security;
no published SP document addresses Bluetooth privacy controls at the depth
needed for institutional deployment guidance — which emission controls to
enable, what patch-validation steps to take, how to scope an asset inventory
of BLE emitters in a protected facility. A dedicated guidance document covering
LE Privacy (RPA rotation, payload discipline, LESC enforcement), asset
inventory, and medical-device segmentation would fill this gap and anchor the
operator-level recommendations in this section to a NIST-citable source.
**Which body:** NIST. **Document type:** Special Publication (guidance, not
mandate). **Status:** Gap; no active project identified as of 2026-05-07.

**NIST: contribute analysis and measurement capacity to the cross-platform
DULT ecosystem standard.** The Detecting Unwanted Location Trackers
specification `[ref:dult-spec-2024]` was adopted by the Bluetooth SIG in 2024
with Apple, Google, and Samsung participation. NIST has a role in providing
independent measurement validation (does the detection actually work across
tracker generations? what is the false-negative rate?) and in contributing
requirements language if DULT becomes a regulatory mandate. **Which body:**
NIST National Cybersecurity Center of Excellence (NCCoE). **Document type:**
NIST IR or practice guide. **Status:** Active — DULT mandate trajectory is in
progress through FAA/DOT; NIST measurement support would strengthen the
regulatory basis.
`[ref:dult-spec-2024]`

**FCC: incorporate Bluetooth-security fuzz-test attestation into the
Equipment Authorization / Part 15 certification process.** The FCC's
equipment authorization rules (47 CFR Part 15) require RF-emission
measurements but have no requirement for software security testing of the
Bluetooth stack running on the certified device. A rule requiring applicants
to certify that the Bluetooth controller and host stack have been subjected to
protocol-level fuzz testing using a defined corpus would create a market-entry
security gate. The SIG TSPC fuzz requirement (above) and the FCC certification
gate could be aligned so a single test campaign satisfies both. **Which body:**
FCC. **Document type:** Notice of Proposed Rulemaking (NPRM) under 47 CFR
Part 15. **Status:** Not active; requires FCC initiative or Congress direction.

**FAA / DOT: extend the DULT mandate to cover all BLE-capable tracking
devices sold or imported in the United States, not only those branded as
personal-item trackers.** The current DULT deployment is voluntary — Apple,
Google, and Samsung participation is cooperative. A regulatory mandate
requiring all BLE devices that participate in crowd-sourced location networks
to implement the DULT detection protocol would close the gap created by
non-participating vendors. The FAA Reauthorization Act of 2024 directed DOT
to initiate rulemaking on anti-stalking tracking technology; Bluetooth SIG
DULT `[ref:dult-spec-2024]` is the natural technical reference for that
rulemaking. **Which body:** DOT (with FAA authority over drone-related
tracking applications). **Document type:** Final rule under DULT mandate
rulemaking. **Status:** Active (DOT rulemaking initiated; DULT referenced in
FAA Reauthorization Act of 2024).
`[ref:dult-spec-2024]` `[ref:heinrich2022airguard]`

**CISA: issue periodic advisories specifically on Bluetooth controller-
firmware CVE classes, modeled on the SweynTooth and BrakTooth disclosure
patterns.** CISA's ICS-CERT and CERT/CC advisories covered BrakTooth and
SweynTooth individually; a periodic advisory pattern specifically for
Bluetooth parser-class vulnerabilities — analogous to CISA's Binding
Operational Directive pattern for known-exploited vulnerabilities — would
signal to operators that this class of vulnerability is recurrent and
requires a standing patch-monitoring process, not one-time remediation.
The advisory series should include a recommended operator checklist (asset
inventory, patch verification, compensating control for unpatched devices)
drawn from the operator section above. **Which body:** CISA. **Document
type:** Joint advisory (with CISA/FBI format); or CISA Known Exploited
Vulnerability category for Bluetooth parser class. **Status:** No active
series; periodic advisories exist but are one-off per disclosure.
`[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`

**FTC: extend enforcement authority to commercial BLE tracking platforms that
violate the DULT detection requirement or applicable PIPA-equivalent principles.**
Commercial stalkerware applications that exploit BLE tracking without DULT
compliance are a direct harm to domestic-abuse and stalking victims. The FTC's
Section 5 unfair-practices authority, applied to tracker vendors who ship
devices without DULT detection capability after the mandate effective date,
provides an enforcement backstop beyond voluntary compliance. **Which body:**
FTC. **Document type:** Enforcement action (Section 5 complaint); advisory
opinion on DULT compliance obligations. **Status:** FTC has enforcement
authority; no Bluetooth-specific DULT enforcement guidance has been issued
as of 2026-05-07.
`[ref:dult-spec-2024]`

**ETSI: strengthen EN 303 645 v2 with Bluetooth-specific provisions.** ETSI
EN 303 645 (Cyber Security for Consumer IoT) is the dominant consumer-device
security standard referenced by UK PSTI, EU CRA, and analogous regulatory
regimes. The current standard's privacy provisions (Provision 5.8: minimize
the data collected and processed) are generic. A Bluetooth-specific annex
to v2 — or an amendment — should specify: default-LESC-on requirement,
maximum RPA rotation interval (recommended ≤ 3 minutes for sensitive device
classes), default name-omission posture for device classes that advertise in
public spaces, and DULT compliance for tracker-capable devices. **Which body:**
ETSI Technical Committee Cybersecurity (TC CYBER). **Document type:** Standard
amendment or v2 annex. **Status:** EN 303 645 v2 development is ongoing as
of 2026-05-07; comment periods are open to member organizations.

**Summary for regulators and standards bodies.** The most consequential single
action is the Bluetooth SIG adding mandatory fuzz testing to the QDID
qualification gate — it propagates to every new chipset shipped globally and
is achievable through the SIG's internal governance without legislative action.
The most consequential regulatory action is the DOT DULT rulemaking for
unwanted-tracker detection, because it has an active legislative mandate and
closes the Class 6 tracking-by-design harm for the largest victim population.

---

## Privacy-advocacy / policy

What advocacy organizations and policy-shaping NGOs — EFF, ACLU, AccessNow,
Privacy International, Citizen Lab, and analogous organizations — can
productively focus on.

**Advocate for a cross-platform unwanted-tracker detection mandate with
criminal penalties for non-compliant vendors.** The DULT specification
`[ref:dult-spec-2024]` exists; the DOT rulemaking authority exists; what
is missing is sustained advocacy pressure to complete the rulemaking and to
include criminal liability for vendors who deploy BLE trackers without DULT
compliance after the mandate effective date. AirGuard `[ref:heinrich2022airguard]`
and similar measurement studies provide the research basis; advocacy
organizations can amplify the harm evidence, represent affected victims in
the comment process, and advocate for penalty levels that are not merely
cost-of-doing-business for large tracker vendors. **Primary bodies to engage:**
DOT/FAA comment process; state legislatures with anti-stalking update bills.
`[ref:dult-spec-2024]` `[ref:heinrich2022airguard]`

**Push for patch-update transparency on consumer devices — a right-to-know
how long a device's Bluetooth firmware has been unpatched.** End-users
purchasing smart speakers, IoT sensors, and wearable devices have no
visibility into whether the embedded Bluetooth firmware has received the KNOB
`[ref:antonioli2019knob]`, BIAS `[ref:antonioli2020bias]`, or BrakTooth
`[ref:garbelini2021braktooth]` patches, or when the device's firmware was
last updated. Mandating a machine-readable "last Bluetooth firmware update"
field in product documentation — analogous to a nutrition label — combined
with a minimum-support-lifetime disclosure ("this device's Bluetooth firmware
will receive security updates until YYYY-MM-DD") would enable informed
purchasing and create market pressure for longer support windows.
**Primary bodies to engage:** FTC; CPSC; EU CRA comment process; state
attorney general offices. `[ref:antonioli2019knob]` `[ref:antonioli2020bias]`

**Advocate for privacy-impact disclosure parity on consumer-device packaging.**
A consumer purchasing a CGM, hearing aid, or fitness tracker has no way to
determine from the package whether the device emits a permanent BD_ADDR, a
stable advertising name, or manufacturer-specific data that persists across
RPA rotations — all of which Becker et al. `[ref:becker2019ble]` showed are
sufficient for passive tracking without any connection. Privacy disclosures
should be as prominent and standardized as the Bluetooth certification logo
on the package. Advocacy organizations can model a disclosure format and
advocate for it through FTC's commercial disclosure authority and through the
EU CRA's privacy-by-design requirements. `[ref:becker2019ble]`

**Fund public-interest measurement research on BLE tracking adoption rates
and patch-state distributions.** The §07 taxonomy repeatedly notes open
measurement gaps: what fraction of shipped devices have received the KNOB
errata? What fraction of BLE medical devices use Legacy pairing with
NoInputNoOutput IO capability? How many consumer devices in urban environments
have non-rotating advertising payloads despite RPA rotation? These are
policy-critical questions that cannot be answered without systematic passive
BLE scanning studies, and such studies require both ethical review and
independent funding that industry has no incentive to supply. Organizations
like Citizen Lab, the Center for Democracy and Technology, and academic
research groups can fill this gap. **Primary funding bodies to engage:**
NSF (CNS program); DARPA I2O; EFF's deeplinks research arm.

**Sustain advocacy presence at the Bluetooth SIG.** The SIG is an
industry-only membership body; its governance is driven by chipset vendors,
smartphone manufacturers, and peripheral makers. Non-industry perspectives
— consumer safety, privacy, accessibility — have no formal seat at the
table. Organizations like EFF, the Open Technology Institute, and AccessNow
can engage through SIG associate membership or through the public-comment
processes that accompany major specification releases. The most productive
single engagement point is the Core specification revision process, where
the Privacy Considerations chapter and the QDID qualification requirements
are set. **Specific target:** the SIG's Security Expert Group review cycle
for Core 5.5 / 6.0 (schedule not yet public as of 2026-05-07).

**Engage IETF on cross-protocol identifier-rotation discipline at the
architecture level.** The Becker et al. RPA correlation attack
`[ref:becker2019ble]` is the Bluetooth instance of a broader cross-protocol
identifier discipline problem: MAC randomization (802.11), DHCP client
identity (RFC 7844 `[ref:rfc7844]`), and BLE RPA rotation are all deployed
independently with no coordination. A device that successfully randomizes
its Wi-Fi MAC but still advertises a stable BD_ADDR is only partly protected.
The IETF — which has addressed DHCP anonymity via RFC 7844, and which has
the mandate to address cross-layer privacy coordination in its Security Area
— is the appropriate standards body for a coordinated cross-protocol
identifier-rotation policy framework. Advocacy organizations can raise this
at IETF through the Usable Security and PEARG (Privacy Enhancements and
Assessments Research Group) working groups. `[ref:becker2019ble]`
`[ref:rfc7844]`

**Support litigation against stalker-as-a-service applications that exploit
BLE tracking without DULT compliance.** Commercial applications that market
themselves as parental controls or asset trackers while knowingly enabling
non-consensual surveillance represent a distinct category from naive hardware
manufacturers. Advocacy legal teams at organizations like ACLU and the
Electronic Privacy Information Center (EPIC) can support class-action
litigation against vendors who ship BLE tracking devices with awareness of
their stalking use and without DULT compliance, particularly after a DOT
mandate effective date. The AirGuard `[ref:heinrich2022airguard]` paper and
the DULT specification `[ref:dult-spec-2024]` provide the technical
standard-of-care evidence for such litigation.
`[ref:heinrich2022airguard]` `[ref:dult-spec-2024]`

**Summary for advocacy organizations.** The most immediate leverage is in
the active DOT/FAA DULT rulemaking — the legislative mandate exists and the
comment window is the practical intervention point. Funding independent
measurement research is the highest-value long-term investment because
without empirical data on field adoption rates and patch-state distributions,
the policy arguments rest on attack-paper evidence alone rather than on
population-scale deployment evidence. The SIG engagement is lower-leverage
but essential for preventing backsliding on privacy provisions in future Core
revisions.

---

## Cross-reference matrix

Each row is a mitigation ID (kebab-case, introduced in this section). Columns
are attack IDs from §05 and failure-mode class IDs from §07. ✓ = directly
counters; ◐ = partially counters; blank = does not apply.

Caption: Mitigation × threat coverage matrix — read across rows to see what
each mitigation addresses; read down columns to see what addresses each threat.

**§05 attack ID abbreviations in column headers:** `knob`, `bias`, `tk` (ble-legacy-tk-recovery), `bborne` (blueborne), `btooth` (bleedingtooth), `brktooth` (braktooth), `swntooth` (sweyntooth), `inj` (injectable), `rpa-corr` (rpa-cross-payload-correlation), `findmy` (findmy-anon-tracking), `airtag` (airtag-stalking), `bluffs`, `btlejack`, `e0` (e0-cipher-deprecated), `bsbj` (bluesnarf-bluejack-historical).

**§07 failure-mode class abbreviations:** `C1` (LMP/LL controller parser), `C2` (pairing-protocol design), `C3` (host-stack memory-safety), `C4` (identifier-rotation inadequacy), `C5` (connection-state injection), `C6` (tracking-by-design), `C7` (cryptographic weakness historical).

| Mitigation ID | Role | `knob` | `bias` | `tk` | `bborne` | `btooth` | `brktooth` | `swntooth` | `inj` | `rpa-corr` | `findmy` | `airtag` | `bluffs` | `btlejack` | `e0` | `bsbj` | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `vendor-memory-safe-firmware` | Vendor | | | | ◐ | ◐ | ✓ | ✓ | | | | | | | | | ✓ | | ◐ | | | | |
| `vendor-fuzz-testing` | Vendor | | | | ◐ | ◐ | ✓ | ✓ | | | | | | | | | ✓ | | ◐ | | | | |
| `vendor-cve-patch-sla` | Vendor | ◐ | ◐ | | ◐ | ◐ | ◐ | ◐ | | | | | ◐ | | | ◐ | ◐ | ◐ | ◐ | | | | |
| `vendor-constant-time-crypto` | Vendor | ◐ | ◐ | | | | | | | | | | ◐ | | ◐ | | | ◐ | | | | | ◐ |
| `vendor-csa2-default` | Vendor | | | | | | | | ✓ | | | | | ◐ | | | | | | | ✓ | | |
| `vendor-rpa-short-interval` | Vendor | | | | | | | | | ✓ | ◐ | ◐ | | | | | | | | ✓ | | | |
| `vendor-payload-rotation` | Vendor | | | | | | | | | ✓ | | | | | | | | | | ✓ | | | |
| `vendor-ead-default` | Vendor | | | | | | | | | ✓ | | | | | | | | | | ✓ | | | |
| `vendor-mesh-private-beacon` | Vendor | | | | | | | | | ◐ | | | | | | | | | | ◐ | | | |
| `vendor-qdid-chipset-disclosure` | Vendor | ◐ | ◐ | | ◐ | ◐ | ◐ | ◐ | | | | | ◐ | | | | ◐ | ◐ | ◐ | | | | |
| `integrator-bt-off-by-default` | Integrator | | | | ✓ | ✓ | ✓ | ✓ | | | | | | | | ✓ | ✓ | | ✓ | | | | |
| `integrator-no-lesc-downgrade` | Integrator | ◐ | ◐ | ✓ | | | | | | | | | ◐ | | ◐ | | | ✓ | | | | | ◐ |
| `integrator-generic-names` | Integrator | | | | | | | | | ✓ | | | | | | | | | | ✓ | | ◐ | |
| `integrator-dult-inclusion` | Integrator | | | | | | | | | | ✓ | ✓ | | | | | | | | | | ✓ | |
| `integrator-patch-sla-contract` | Integrator | ◐ | ◐ | | ◐ | ◐ | ◐ | ◐ | | | | | ◐ | | | | ◐ | ◐ | ◐ | | | | |
| `integrator-hci-extension-lockdown` | Integrator | | | | ◐ | ◐ | | | | | | | | | | | ◐ | | ◐ | | | | |
| `integrator-addr-offset-discipline` | Integrator | | | | | | | | | ◐ | | | | | | | | | | ◐ | | | |
| `integrator-privacy-impact-datasheet` | Integrator | | | | | | | | | ◐ | | ◐ | | | | | | | | ◐ | | ◐ | |
| `operator-bt-off-policy` | Operator | | | | ✓ | ✓ | ✓ | ✓ | | | | | | | | ✓ | ✓ | | ✓ | | | | |
| `operator-asset-register` | Operator | ◐ | ✓ | | ◐ | | ◐ | ◐ | ◐ | | | ◐ | | | | | ◐ | ◐ | | | | ◐ | |
| `operator-quarterly-repair` | Operator | ✓ | ✓ | | | | | | | ◐ | | | ✓ | | | | ◐ | ✓ | | ◐ | | | |
| `operator-faraday-shielding` | Operator | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | | ✓ |
| `operator-patch-sla-tracking` | Operator | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | | | | | ✓ | | | | ✓ | ✓ | ✓ | | | | |
| `operator-tscm-ble-scanning` | Operator | ◐ | ◐ | | ◐ | | ◐ | ◐ | ◐ | ◐ | ◐ | ✓ | | ◐ | | | ◐ | | | ◐ | | ✓ | |
| `operator-medical-device-segmentation` | Operator | | | ◐ | | | | ✓ | ✓ | | | | | | | | | | | | ✓ | | |
| `operator-hci-mdm-restriction` | Operator | | | | ✓ | ✓ | | | | | | | | | | | ◐ | | ✓ | | | | |
| `operator-approved-device-list` | Operator | | ✓ | | ◐ | | ◐ | | | | | ◐ | | | | | ◐ | ✓ | | | | ◐ | |
| `enduser-bt-off-habit` | End-user | | | | ✓ | ✓ | ✓ | ✓ | | | | | | | | | ✓ | | ✓ | | | | |
| `enduser-os-updates` | End-user | ◐ | ◐ | | ✓ | ✓ | ◐ | ◐ | | | | | ◐ | | | | ◐ | ◐ | ✓ | | | | |
| `enduser-tracker-detection` | End-user | | | | | | | | | | ✓ | ✓ | | | | | | | | | | ✓ | |
| `enduser-no-unknown-pairing` | End-user | | ◐ | ◐ | | | | | | | | | | | | | | ◐ | | | | | |
| `enduser-bond-cleanup` | End-user | | ✓ | | | | | | | | | | | | | | | ✓ | | | | | |
| `enduser-generic-names` | End-user | | | | | | | | | ✓ | | | | | | | | | | ✓ | | | |
| `enduser-bt-off-sensitive` | End-user | | | | ✓ | ✓ | ✓ | ✓ | | | | | | | | | ✓ | | ✓ | | | | |
| `reg-sig-fuzz-gate` | Regulator | | | | ◐ | ◐ | ✓ | ✓ | | | | | | | | | ✓ | | ◐ | | | | |
| `reg-sig-legacy-deprecation` | Regulator | ◐ | | ✓ | | | | | | | | | ◐ | | ◐ | | | ✓ | | | | | ◐ |
| `reg-sig-mitm-mandate` | Regulator | | | ✓ | | | | | | | | | | | | | | ✓ | | | | | |
| `reg-nist-bt-guidance` | Regulator | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | | ◐ | | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ |
| `reg-nist-dult-measurement` | Regulator | | | | | | | | | | ◐ | ✓ | | | | | | | | | | ✓ | |
| `reg-fcc-fuzz-cert` | Regulator | | | | ◐ | ◐ | ✓ | ✓ | | | | | | | | | ✓ | | ◐ | | | | |
| `reg-dot-dult-mandate` | Regulator | | | | | | | | | | ✓ | ✓ | | | | | | | | | | ✓ | |
| `reg-cisa-parser-advisories` | Regulator | | | | ◐ | ◐ | ✓ | ✓ | | | | | | | | | ✓ | | ◐ | | | | |
| `reg-ftc-dult-enforcement` | Regulator | | | | | | | | | | ◐ | ✓ | | | | | | | | | | ✓ | |
| `reg-etsi-en303645-bt-annex` | Regulator | | | ◐ | ◐ | | ◐ | ◐ | | ◐ | | ◐ | | | | | ◐ | ◐ | | ◐ | | ◐ | |
| `adv-dult-mandate-advocacy` | Advocacy | | | | | | | | | | ✓ | ✓ | | | | | | | | | | ✓ | |
| `adv-patch-transparency` | Advocacy | ◐ | ◐ | | ◐ | ◐ | ◐ | ◐ | | | | | ◐ | | | | ◐ | ◐ | ◐ | | | | |
| `adv-privacy-disclosure-parity` | Advocacy | | | | | | | | | ◐ | | ◐ | | | | | | | | ◐ | | ◐ | |
| `adv-measurement-research-funding` | Advocacy | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | | ◐ | ◐ | ◐ | ◐ | | | | ◐ | ◐ | ◐ | ◐ | | ◐ | |
| `adv-sig-engagement` | Advocacy | ◐ | ◐ | ◐ | | | ◐ | ◐ | | ◐ | | ◐ | ◐ | | | | ◐ | ◐ | | ◐ | | ◐ | |
| `adv-ietf-cross-protocol` | Advocacy | | | | | | | | | ✓ | | | | | | | | | | ✓ | | | |
| `adv-stalkerware-litigation` | Advocacy | | | | | | | | | | | ✓ | | | | | | | | | | ✓ | |
