# 7. Vulnerabilities

CVE-anchored failure-mode taxonomy for Bluetooth. Distinct from §05
(narrative attack catalog) — this section organizes every CVE referenced
in [`attacks.yaml`](attacks.yaml) into structural classes and analyzes why
each class recurs, where the fix responsibility sits, and what remains
practically open as of 2026-05-07.

---

## CVE index

The table below is the union of every CVE listed in `attacks.yaml`
`attacks[].cves` arrays. Attacks with empty `cves` arrays (BLE Legacy
TK recovery, InjectaBLE, RPA cross-payload correlation, Find-My
de-anonymization, AirTag stalking, BTLEJack, E0 historical, and
BlueSnarf / BlueJack historical) are design-level vulnerabilities without
CVE assignments; they appear in the taxonomy in §7.2 but are omitted from
this table. CVSS base scores are drawn from the NVD record where published;
cells are blank where no authoritative score has been assigned.

| CVE | Short name | CVSS v3 | Year | Affected vendor / product / spec rev |
|---|---|---|---|---|
| CVE-2019-9506 | KNOB key-size downgrade | 8.1 | 2019 | All BR/EDR chipsets prior to 2019-08 patch; spec: Core 1.0B – 5.1 |
| CVE-2020-10135 | BIAS legacy-auth bypass | 7.1 | 2020 | All BR/EDR Secure Connections implementations prior to 2020-05 patch; spec: Core 4.2 – 5.2 |
| CVE-2017-0781 | BlueBorne Android BNEP RCE | 8.8 | 2017 | Android (pre-2017-09 patch level) |
| CVE-2017-0782 | BlueBorne Android BNEP priv-esc | 8.8 | 2017 | Android (pre-2017-09 patch level) |
| CVE-2017-0783 | BlueBorne Android BNEP info-leak | 6.5 | 2017 | Android (pre-2017-09 patch level) |
| CVE-2017-0785 | BlueBorne Android SDP info-leak | 6.5 | 2017 | Android (pre-2017-09 patch level) |
| CVE-2017-1000250 | BlueBorne Linux SDP info-leak | 6.3 | 2017 | Linux BlueZ (pre-kernel 4.14 patches) |
| CVE-2017-1000251 | BlueBorne Linux L2CAP stack overflow | 8.0 | 2017 | Linux BlueZ (pre-kernel 4.14 patches) |
| CVE-2017-8628 | BlueBorne Windows BNEP spoofing | 8.1 | 2017 | Windows (pre-MS17-025) |
| CVE-2017-14315 | BlueBorne iOS AudioBluetooth RCE | 9.8 | 2017 | iOS pre-iOS 10 (patched before public disclosure) |
| CVE-2020-12351 | BleedingTooth A2MP type confusion | 8.3 | 2020 | Linux BlueZ (pre-kernel 5.9) |
| CVE-2020-12352 | BleedingTooth HCI stack info-leak | 5.3 | 2020 | Linux BlueZ (pre-kernel 5.9) |
| CVE-2020-24490 | BleedingTooth AUX_ADV_IND heap overflow | 7.0 | 2020 | Linux BlueZ with extended advertising enabled |
| CVE-2021-28139 | BrakTooth ESP32 SCO LMP overwrite | 8.4 | 2021 | Espressif ESP32 |
| CVE-2021-28136 | BrakTooth ESP32 LMP crash | 6.5 | 2021 | Espressif ESP32 |
| CVE-2021-34144 | BrakTooth Intel AX200 truncated LMP_name_req | 6.5 | 2021 | Intel AX200 |
| CVE-2019-17517 | SweynTooth TI CC2640R2 L2CAP overflow | 8.8 | 2019 | Texas Instruments CC2640R2 |
| CVE-2019-17519 | SweynTooth NXP KW41Z LL crash | 6.5 | 2019 | NXP KW41Z |
| CVE-2019-17520 | SweynTooth Dialog DA14585 LL deadlock | 6.5 | 2019 | Dialog DA14585/586 |
| CVE-2019-17522 | SweynTooth Telink TLSR8258 LL crash | 6.5 | 2019 | Telink TLSR8258 |
| CVE-2023-24023 | BLUFFS session-key reuse | 6.8 | 2023 | All BR/EDR Secure Connections implementations prior to post-2023 patch; spec: Core 4.2 – 5.4 |

**Total: 20 CVEs across 6 attack families.**

---

## Failure-mode taxonomy

### Class 1 — LMP / LL parser pre-pairing (controller firmware)

**Description.** This class covers CVEs that fire in the Bluetooth
controller before any pairing exchange begins. The attacker need not hold
a link key or bond credential; it is sufficient to reach the LMP or BLE
Link Layer state machine via a standard page or connection setup. The
affected code is controller firmware, typically written in C, with no
memory-safe language boundary between the radio-facing parser and the chip's
privileged execution context.

The most representative families are BlueBorne (BR/EDR host stacks, 2017),
BrakTooth (BR/EDR LMP across 13 SoC vendors, 2021), and SweynTooth (BLE LL
across 11 SoC vendors, 2020). These are distinct vulnerability instances in
distinct code bases — the shared structural cause is not code reuse but a
set of audit preconditions that make this surface systematically underinspected:

- **Fuzz-coverage gap.** Controller firmware is closed-source in all major
  commercial SoC vendors. The BrakTooth paper `[ref:garbelini2021braktooth]`
  and the SweynTooth paper `[ref:garbelini2020sweyntooth]` both demonstrate
  that a commodity open-source BLE/BR+EDR fuzzer running against physical
  hardware finds critical bugs within days; the bugs they found had been
  present for years across devices shipped in medical, industrial, and IoT
  applications. The implied pre-disclosure state is that vendors' own QA did
  not run protocol-level fuzz campaigns against physical radio stacks.

- **Parser surface breadth.** The LMP opcode set spans 64 opcodes plus an
  extended opcode space; the BLE LL PDU type space covers 17 control PDU
  types plus 64 extended opcodes. Parsing all of them correctly — including
  handling illegally long fields, unexpected opcode sequences, and
  state-machine violations — is a significant correctness surface even for
  a careful implementation.

- **Interoperability pressure.** Controller vendors must interoperate with
  every peer chipset their customers' devices encounter. Parsing defensively
  (rejecting malformed PDUs) risks breaking compatibility with peers that
  produce mildly non-conformant but previously-tolerated frames. The
  commercial pressure favors liberal parsers over strict ones `[ref:bt-core-5-4]`.

- **No cross-vendor parser corpus.** Unlike the IETF or W3C, the Bluetooth
  SIG does not maintain a shared negative-testing corpus. Vendors develop
  parser test suites independently; a bug found in one vendor's LMP parser
  is not automatically tested against every other vendor's stack. The
  BrakTooth disclosure simultaneously revealed bugs in 13 vendors' chipsets
  for what were in some cases trivially similar fuzzing patterns
  `[ref:garbelini2021braktooth]`.

**Why it keeps recurring.** Each BrakTooth / SweynTooth wave finds bugs
that were present across years of shipping products. The fundamental issue is
that protocol-level fuzz testing of closed-source controller firmware requires
physical radio access to the device, specialized test tooling, and
coordinated disclosure across many vendors — none of which the market
naturally incentivizes. Certification testing (Bluetooth SIG QDID) validates
interoperability, not security.

**CVEs in this class:**

- `CVE-2021-28139` — BrakTooth: Espressif ESP32 LMP handler allows arbitrary
  memory write via malformed LMP PDU during connection setup; RCE severity.
  `[ref:garbelini2021braktooth]`
- `CVE-2021-28136` — BrakTooth: Espressif ESP32 crash via duplicate LMP_io_capability_req
  PDU sequence; denial of service. `[ref:garbelini2021braktooth]`
- `CVE-2021-34144` — BrakTooth: Intel AX200 crash via truncated LMP_name_req
  response during pairing window. `[ref:garbelini2021braktooth]`
- `CVE-2019-17517` — SweynTooth: Texas Instruments CC2640R2 L2CAP length field
  overflow via malformed CONNECT_IND; packet heap overflow. `[ref:garbelini2020sweyntooth]`
- `CVE-2019-17519` — SweynTooth: NXP KW41Z crash via out-of-spec connection
  interval in CONNECT_IND. `[ref:garbelini2020sweyntooth]`
- `CVE-2019-17520` — SweynTooth: Dialog DA14585/586 LL deadlock via invalid
  channel map in CONNECT_IND; device becomes unresponsive until power cycle.
  `[ref:garbelini2020sweyntooth]`
- `CVE-2019-17522` — SweynTooth: Telink TLSR8258 crash via malformed CONNECT_IND
  WinSize/WinOffset values. `[ref:garbelini2020sweyntooth]`

**§05 attacks in this class:** `braktooth`, `sweyntooth`. The BlueBorne
host-stack CVEs are assigned to Class 3 (host-stack memory-safety) below
because the parser path enters userspace or kernel space above HCI, not
controller firmware.

---

### Class 2 — Pairing-protocol design flaws (spec-level)

**Description.** This class covers vulnerabilities that arise from design
choices in the Core specification's pairing and key-derivation procedures,
not from implementation bugs. The distinguishing property is that a correct,
fully-conforming implementation of the affected Core revision is still
vulnerable. The fix requires a spec errata or revision and typically adds a
new mandatory behavior that both peers must support for the fix to be
bilateral.

The canonical instances are KNOB (CVE-2019-9506), BIAS (CVE-2020-10135),
and BLUFFS (CVE-2023-24023). Together, they represent a decade of research
showing that the BR/EDR Secure Connections mode — the ostensibly most
secure pairing path — contains layered design weaknesses in key-size
negotiation, authentication commitment, and session-key derivation. Antonioli
et al. document these three attacks explicitly as a connected series
`[ref:antonioli2023bluffs]` `[ref:antonioli2020bias]` `[ref:antonioli2019knob]`.

**Why this class recurs.** Two structural constraints sustain it:

1. **Legacy compatibility.** The Core specification has maintained backward
   compatibility with the LMP negotiation protocol since Core 1.0B. The
   KNOB attack is possible precisely because the `LMP_encryption_key_size_req`
   negotiation was never given a mandatory minimum until it was exploited
   `[ref:antonioli2019knob]`. Each successive errata adds a constraint
   (minimum key size 7 bytes; mandatory mutual authentication; session RAND
   uniqueness) while retaining the underlying negotiation structure that
   created the weakness. An attacker who can induce a downgrade to a
   pre-errata firmware version regains the vulnerability.

2. **SIG errata velocity.** The SIG errata process is committee-driven;
   the gap between public disclosure and a published errata has been months
   in each case (KNOB: disclosed 2019-08-14, errata same day by coordination;
   BIAS: disclosed 2020-05-18, errata BT-2020-00002 coordinated; BLUFFS:
   disclosed 2023-11-26, errata coordinated). But "errata published" is not
   "errata shipped." Vendor firmware incorporating the errata behavior
   reaches devices months to years later, and legacy-device populations
   that cannot receive firmware updates never receive it at all.

**CVEs in this class:**

- `CVE-2019-9506` — KNOB: `LMP_encryption_key_size_req` downgrade to 1 octet
  reduces session-key entropy to 256 values, enabling real-time brute force
  against the captured ciphertext. Spec: Core 1.0B – 5.1.
  `[ref:antonioli2019knob]`
- `CVE-2020-10135` — BIAS: BR/EDR Secure Connections authentication commitment
  does not mandate mutual authentication, allowing a device to impersonate a
  bonded peer by masquerading as the responding side and sending a zero-value
  authentication response that is accepted. Spec: Core 4.2 – 5.2.
  `[ref:antonioli2020bias]`
- `CVE-2023-24023` — BLUFFS: BR/EDR session-key derivation allows reuse of
  prior session RANDs and key-diversifier values, breaking forward and future
  secrecy. Six attack variants demonstrated. Spec: Core 4.2 – 5.4.
  `[ref:antonioli2023bluffs]`

**§05 attacks in this class:** `knob`, `bias`, `bluffs`.

---

### Class 3 — Host-stack memory-safety (OS / kernel / userspace)

**Description.** This class covers memory-corruption vulnerabilities in the
host-side Bluetooth stack: the kernel driver, BlueZ daemon, OS Bluetooth
service, or platform Bluetooth framework. Unlike Class 1, these bugs are in
the host software above the HCI boundary — the controller passes data up via
HCI ACL/event packets, and the host parser fails to bound-check or type-check
the payload correctly. The execution context is typically kernel-privileged
(Linux kernel BlueZ subsystem, Windows kernel BT driver) or system-privileged
(Android Bluetooth daemon).

BlueBorne (2017) `[ref:seri2017blueborne]` and BleedingTooth (2020)
`[ref:nguyen2020bleedingtooth]` are the two major disclosed instances.
BlueBorne hit Android (four CVEs), Linux (two CVEs), and Windows (one CVE)
simultaneously — a particularly stark demonstration that host-stack parsers
for the same protocol had independent memory-safety failures across three major
operating systems in the same disclosure window. BleedingTooth focused on
Linux BlueZ and produced three CVEs of different classes (type confusion, info
leak, and heap overflow triggered by a malformed Extended Advertising event —
the last requiring no prior connection).

**Why this class recurs.** Host Bluetooth stacks in all major operating
systems are implemented in C or C++. The parsing surface is broad: L2CAP
(segmentation/reassembly, configuration negotiation, COC establishment), SDP
(service record TLV parsing), ATT (attribute handle table), RFCOMM, BNEP,
and — since Core 5.0 — Extended Advertising HCI events that can carry payloads
fragmented across multiple HCI events. Each new Core revision that adds a new
HCI event or PDU type extends the attack surface of every host stack that
implements it. The BleedingTooth CVE-2020-24490 vector is a direct example:
Extended Advertising (a Core 5.0 addition) introduced a new heap-overflow
path in BlueZ that had no equivalent in the pre-5.0 code base
`[ref:nguyen2020bleedingtooth]`.

The correction path (memory-safe language rewrite, or pervasive use of
sanitizers and bounds annotations) is architecturally expensive and has not
been completed in any major OS Bluetooth stack as of 2026-05-08. No
formalized Rust rewrite of Linux BlueZ has been announced as of this
writing; sanitizer-and-fuzz hardening is the realistic incremental path.

**CVEs in this class:**

- `CVE-2017-0781` — BlueBorne Android: BNEP `BNEP_FILTER_NET_TYPE_SET`
  remote code execution via heap overflow; no authentication required.
  `[ref:seri2017blueborne]`
- `CVE-2017-0782` — BlueBorne Android: BNEP `BNEP_FILTER_MULTI_ADDR_SET`
  privilege escalation; OOB write in Bluetooth system daemon. `[ref:seri2017blueborne]`
- `CVE-2017-0783` — BlueBorne Android: L2CAP information leak from
  Android Bluetooth daemon; attacker can read process memory. `[ref:seri2017blueborne]`
- `CVE-2017-0785` — BlueBorne Android: SDP record field OOB read; information
  leak enabling construction of subsequent exploitation chain. `[ref:seri2017blueborne]`
- `CVE-2017-1000250` — BlueBorne Linux: BlueZ SDP record processing OOB read;
  information leak. `[ref:seri2017blueborne]`
- `CVE-2017-1000251` — BlueBorne Linux: BlueZ L2CAP stack buffer overflow
  via malformed configuration response; remote code execution in kernel
  context. `[ref:seri2017blueborne]`
- `CVE-2017-8628` — BlueBorne Windows: Windows Bluetooth driver BNEP spoofing
  vulnerability enabling man-in-the-middle; information disclosure. `[ref:seri2017blueborne]`
- `CVE-2017-14315` — BlueBorne iOS: AppleAudioBluetooth heap overflow via
  malformed LEAP audio packet; remote code execution. Patched silently
  pre-iOS 10 release before public disclosure. `[ref:seri2017blueborne]`
- `CVE-2020-12351` — BleedingTooth Linux: BlueZ A2MP (AMP Manager Protocol)
  type confusion via malformed L2CAP SDU before A2MP channel establishment;
  heap write-what-where primitive in kernel context; RCE. `[ref:nguyen2020bleedingtooth]`
- `CVE-2020-12352` — BleedingTooth Linux: BlueZ HCI event handler uninitialized
  stack data leak from A2MP packet parsing; information leak usable as
  ASLR-bypass aid for CVE-2020-12351. `[ref:nguyen2020bleedingtooth]`
- `CVE-2020-24490` — BleedingTooth Linux: BlueZ Extended Advertising HCI event
  heap overflow; malformed `AUX_ADV_IND` chain arriving before any connection;
  RCE possible from advertising channel with no prior association.
  `[ref:nguyen2020bleedingtooth]`

**§05 attacks in this class:** `blueborne`, `bleedingtooth`.

---

### Class 4 — Identifier-rotation inadequacy by design (LE privacy)

**Description.** The Bluetooth LE privacy mechanism — Resolvable Private
Addresses (RPA) — was designed to prevent passive tracking by rotating the
48-bit LE address on a timer (recommended maximum: 15 minutes, Core 5.4
§10.7.2.2) `[ref:bt-core-5-4]`. Becker, Li, and Starobinski demonstrated
in 2019 that RPA rotation alone is insufficient when the advertising payload
(Local Name, Manufacturer Specific Data, Service UUIDs, TX Power Level)
remains stable across rotation boundaries `[ref:becker2019ble]`. The address
changes but the payload fingerprint allows a passive observer to correlate
observations before and after each rotation, effectively tracking the device
without ever resolving the RPA.

This is a design-level vulnerability of the privacy mechanism. The CVE process
has not assigned a CVE identifier to RPA cross-payload correlation because it
is a consequence of the spec design rather than an implementation deviation —
the device is conforming to the Core spec and still trackable. This is the same
category as KNOB before 2019: the spec itself is the root cause, but the CVE
process is not designed to capture "the specification's intended behavior
creates a privacy harm."

Effective mitigation requires concurrent payload rotation — changing all stable
AD fields at the same time as the RPA rotation. This is not mandated by Core
5.4; it is recommended but remains implementation-dependent `[ref:bt-core-5-4]`.
Some operating systems (iOS 14+, Android 12+) rotate partial payload elements
in conjunction with RPA rotation, but implementations vary by application and
by device class; CGMs, asset beacons, and IoT sensors typically do not.

**Why this belongs in §07.** Including it alongside CVE-bearing classes is
deliberate. The CVE index captures what has been formally cataloged. The
taxonomy should also capture what has been formally demonstrated to cause
privacy harm through published research, even when the CVE process declines
to assign an identifier. The distinction matters for anyone using this
section to scope a vulnerability assessment: a device population whose
RPA rotation is not accompanied by payload rotation is measurably trackable
by any passive listener with commodity hardware, regardless of the CVE catalog.

**CVEs in this class:** None formally assigned. See `attacks.yaml` entry
`rpa-cross-payload-correlation`.

**§05 attacks in this class:** `rpa-cross-payload-correlation`.

---

### Class 5 — Connection-state injection (BLE link layer)

**Description.** The InjectaBLE attack `[ref:cayre2021injectable]`
demonstrates that an attacker who has passively sniffed the `CONNECT_IND`
PDU of a BLE connection can compute the subsequent data-channel hop sequence
(Access Address, CRCInit, channel map, hop increment, SCA) and inject
counterfeit PDUs into established connection events. The attack uses Channel
Selection Algorithm 1 (CSA1), which is deterministic given the connection
parameters visible in `CONNECT_IND`. The attacker transmits on the computed
next channel within the connection interval, arriving at the receiver before
or alongside the legitimate Central transmission; the Peripheral cannot
distinguish the injected frame from the real one.

No CVE has been assigned to InjectaBLE. The question of whether this
constitutes a CVE-class vulnerability — rather than an architectural
property of the BLE link layer — is unresolved. The argument against CVE
assignment: CSA1 is a published, documented algorithm; connection parameters
are transmitted in the clear by design; and the spec does not claim the
hop sequence is a security control. The argument for CVE assignment or at
minimum a SIG-level response: the attack enables traffic injection into
encrypted-but-authenticated-in-plaintext connections, with no practical
countermeasure short of moving to CSA2 and link-layer encryption. CSA2
(Core 5.0) reduces hop predictability but does not eliminate it if the
`CONNECT_IND` was sniffed, because CSA2 is also deterministic given the
parameters `[ref:bt-core-5-4]`.

The `injectable` attack entry notes that `fixed_in` is empty — the Core
specification has not issued an errata or mandatory behavior change in
response to this disclosure as of 2026-05-07. The practical mitigation
is link-layer encryption (which makes injected plaintext payloads useless
for data exfiltration but does not prevent injection-induced state disruption).

**CVEs in this class:** None formally assigned. See `attacks.yaml` entry
`injectable`.

**§05 attacks in this class:** `injectable`. See also `btlejack` for the
related sniffing and hijacking methodology.

---

### Class 6 — Tracking-by-design / unwanted-tracker surface

**Description.** Find-My ecosystem devices (Apple AirTag, Find-My-compatible
accessories) use BLE advertising to participate in crowd-sourced location
networks. The privacy design is public-key-based: the device rotates its
advertising identifier using a sequence of ephemeral public keys derived from
the owner's master key; only the owner (who has the private key) can link
observations to their device. Heinrich et al. analyzed the scheme in 2021
`[ref:heinrich2021openhaystack]` and in 2022 `[ref:heinrich2022airguard]`.

The tracking-by-design class has two distinct sub-problems:

1. **Observer-side de-anonymization.** An adversary who possesses a target's
   advertised public keys (through cooperation, legal process, or prior
   observation) can correlate Find-My advertising PDUs across time and space
   to reconstruct the device's trajectory. This is architectural: the
   public-key-based scheme is exactly as linkable as its keys; the scheme
   was designed to enable the owner to perform location queries, and any
   party with the same keys can do the same. `[ref:heinrich2021openhaystack]`

2. **Non-consensual physical planting.** An AirTag planted on or in a person's
   belongings without their knowledge enables surveillance of that person's
   movements through the Find-My network. Apple and Google's Detecting Unwanted
   Location Trackers (DULT) specification `[ref:dult-spec-2024]` provides a
   cross-platform detection mechanism (GATT service UUID, audible alert,
   identifier rotation schedule), but the DULT mechanism is a detection
   after-the-fact response, not a prevention. `[ref:heinrich2022airguard]`

Neither sub-problem carries a CVE. This is the same structural gap as Class 4:
the devices conform to their published specifications; the harm is an
architectural property, not a deviation. DULT represents the ecosystem's
answer to sub-problem 2, but it addresses detection, not prevention, and
its cross-platform uniformity depends on tracker vendor compliance.

**CVEs in this class:** None formally assigned. See `attacks.yaml` entries
`findmy-anon-tracking`, `airtag-stalking`.

**§05 attacks in this class:** `findmy-anon-tracking`, `airtag-stalking`.

---

### Class 7 — Cryptographic weakness — historical

**Description.** The E0 stream cipher, introduced in Core 1.0B as the
session encryption algorithm for BR/EDR, was the subject of academic
cryptanalysis beginning in 2001 `[ref:bt-core-5-4]`. Fluhrer and Lucks (2001)
and Lu et al. (2004) demonstrated weaknesses in E0's key-stream generator
that reduce the effective key space below the nominal 128-bit maximum. The
practical exploitability of E0 depends on capturing sufficient ciphertext —
which in turn requires following the BR/EDR frequency-hop sequence — and is
substantially aided by KNOB-reduced key entropy. A 1-byte KNOB-downgraded
session key is instantly breakable regardless of cipher; a 16-byte E0 key
with its theoretical weaknesses is harder to exploit under field conditions.

The Core specification deprecated E0 in favor of AES-CCM in Core 5.0 Secure
Connections mode. Devices using Secure Connections mode at both ends use
AES-CCM; devices that negotiate Legacy Encryption (pre-Core-5.0 or
downgrade-induced) continue to use E0. The downgrade path is a concern in
mixed-generation deployments. E0 carries no CVE; it was deprecated by spec
revision rather than disclosed via vulnerability research.

The same class covers LE Legacy pairing's Temporary Key (TK) weakness: TK
is either zero (Just Works association model) or a six-digit decimal passkey
(0–999999, 20-bit effective entropy), trivially brute-forced offline against
a captured pairing exchange. Ryan (2013) demonstrated this with the `crackle`
tool `[ref:ryan2013ble]`. LESC (Core 4.2) replaced TK with an ECDH exchange
(P-256), but LESC adoption depends on both peers implementing and preferring
it — many IoT and medical devices ship with Legacy pairing as the only or
default path. The `ble-legacy-tk-recovery` attack in §05 carries no CVE
for the same reason as E0: the weakness is designed-in, not a deviation.

**CVEs in this class:** None formally assigned (E0 historical academic
cryptanalysis; Legacy TK is a spec design choice, not a CVE-cataloged
implementation bug). See `attacks.yaml` entries `e0-cipher-deprecated`,
`ble-legacy-tk-recovery`.

**§05 attacks in this class:** `e0-cipher-deprecated`, `ble-legacy-tk-recovery`.

---

## Open vulnerabilities

The following status applies as of 2026-05-07. This section ages quickly;
the canonical machine-readable record is `attacks.yaml`'s `affected.fixed_in`
field per attack.

**InjectaBLE (Class 5).** The `attacks.yaml` entry carries `fixed_in: []` —
no Core errata, no mandatory behavior change. The fundamental attack surface
(CONNECT_IND parameters transmitted in the clear, CSA1 hop sequence
deterministic) remains present in all BLE implementations. The practical
mitigation — link-layer encryption — neutralizes the payload-recovery
dimension but does not prevent connection-event disruption or injection of
valid encrypted frames by an attacker who has separately compromised the LTK.
`[ref:cayre2021injectable]`

**RPA cross-payload correlation (Class 4).** No spec fix exists. Core 5.4
recommends concurrent payload rotation alongside RPA rotation but does not
mandate it. The ecosystem of devices that rotate RPA without rotating stable
payload AD fields remains trackable by passive observation.
`[ref:becker2019ble]` `[ref:bt-core-5-4]`

**BLUFFS (Class 2).** The SIG issued a post-CCS 2023 errata enforcing session
RAND uniqueness. However, devices running pre-errata firmware remain
vulnerable. The `attacks.yaml` entry's `fixed_in` cites "post-2023 patches"
— patch deployment across the installed base of BR/EDR devices is multi-year
at best, and devices that cannot receive firmware updates (end-of-life
hardware, embedded systems) will carry the vulnerability indefinitely.
`[ref:antonioli2023bluffs]`

**BIAS (Class 2).** Similarly, the SIG errata (BT-2020-00002, mandatory
mutual authentication) requires firmware updates. The installed-base coverage
of this patch, particularly across consumer audio devices and embedded
peripherals that ship without OTA update mechanisms, is incomplete as of
2026-05-07. `[ref:antonioli2020bias]`

**AirTag / Find-My unwanted tracking (Class 6).** DULT is the ecosystem
response but is a detection mechanism, not a prevention. The architectural
property — crowd-sourced tracking of any device emitting Find-My advertising
PDUs — is preserved by design. `[ref:heinrich2022airguard]`
`[ref:dult-spec-2024]`

**Framing note on "all CVEs are fixed."** Every CVE in the index above has
a vendor advisory or spec errata associated with it. In that narrow sense,
none are "open." The practically important distinction is between
*patched-by-spec* and *patched-in-the-field*:

- A spec errata published the same day as disclosure (KNOB) still takes
  years to reach all shipping devices, because controller firmware
  compilation, validation, OTA update rollout, and end-user uptake each
  add latency.
- Devices that have reached end-of-life support from their manufacturer
  may never receive a patch regardless of the spec status.
- Devices with no OTA update mechanism (many BLE SoC-based IoT sensors,
  medical devices, industrial beacons) require physical replacement.
- Downgrade attacks (KNOB-, BIAS-, BLUFFS-class) can often reactivate a
  patched device's vulnerability by forcing negotiation with an unpatched
  peer.

The CVE status "fixed" should be read as "a fix exists somewhere in the
ecosystem" rather than "the vulnerability is absent from currently-deployed
devices." For the BrakTooth and SweynTooth classes, the affected SoC vendors
issued firmware updates between 2020 and 2022, but the update delivery chain
for embedded IoT devices (medical monitors, industrial sensors, smart-building
controllers) passes through the OEM, the integrator, and the end-operator —
each a potential point of delay or termination.

---

## Vendor-advisory vs. spec-level

For each failure-mode class, the table below records where the fix
responsibility sits, what an effective fix requires of the ecosystem, and
a realistic timeline to broad deployment.

| Class | Fix location | Bilateral? | Practical timeline |
|---|---|---|---|
| **1 — LMP/LL parser pre-pairing** | Vendor firmware patches per SoC | No — attacker targets victim only; victim's patch suffices | Months to years per device class; IoT/medical devices with no OTA update path may never patch |
| **2 — Pairing-protocol design flaws** | SIG spec errata + vendor firmware patches on both peers | Yes — attacker can downgrade to unpatched peer behavior if either peer is unpatched | Decade-scale for full installed-base coverage; active downgrade threat until then |
| **3 — Host-stack memory-safety** | OS / platform vendor patches | No — victim's patch suffices | Months for supported OS versions; unsupported OS versions (EOL Android, legacy Linux kernels) never patch |
| **4 — RPA rotation inadequacy** | Implementation-level (concurrent payload rotation); no spec mandate | No — victim's change suffices | Indeterminate; requires per-application behavioral change across IoT/medical device fleets |
| **5 — Connection-state injection** | No fix issued; link-layer encryption mitigates payload exposure but not injection itself | Partial — encryption mitigates one impact dimension | No timeline; no errata pending |
| **6 — Tracking-by-design** | Ecosystem-level (DULT compliance by tracker vendors; OS-level detection) | N/A — detection, not prevention | Ongoing; DULT adoption began 2024 `[ref:dult-spec-2024]` |
| **7 — Cryptographic weakness (historical)** | Spec deprecation (E0 replaced by AES-CCM in Core 5.0; TK replaced by ECDH in Core 4.2) | Yes — both peers must negotiate the newer mode | Core 5.0 / 4.2 adoption is broad in smartphones/PCs; IoT/medical/legacy peripherals remain on older negotiation paths |

**Key observation on bilateral fix requirements.** Class 2 (pairing-protocol
design flaws) and Class 7 (legacy crypto) are the two classes where an
unpatched peer anywhere in a deployment restores vulnerability across the
entire deployment. This is structurally different from Classes 1 and 3
(host-stack bugs), where patching the victim suffices regardless of the
attacker's device state. The KNOB / BIAS / BLUFFS trilogy is uniquely
difficult to retire precisely because an attacker who controls one endpoint
of a BR/EDR connection can induce the other endpoint to negotiate the
weakened behavior — even if that other endpoint's firmware has applied the
errata — by masquerading as a pre-errata peer.

**Key observation on spec vs. vendor responsibility.** Classes 1 and 3
are vendor-implementation failures on a sound (if silent on minimum bounds)
specification. Classes 2 and 7 are specification design failures that
happened to manifest as vendor-shipped vulnerabilities only because every
vendor was implementing the specification correctly. The regulatory and
liability consequence is different: a spec-level failure is a SIG governance
problem, while an implementation failure is a product-quality problem. KNOB
is spec-level; BrakTooth is implementation-level. The remediation
accountability differs accordingly.
