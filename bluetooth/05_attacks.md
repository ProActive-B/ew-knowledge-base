# 5. Attacks

Narrative catalog of published attacks against Bluetooth. Every attack has a
structured entry in [`attacks.yaml`](attacks.yaml); the narrative here explains
the mechanism for a reader who has not read the original paper. §02 frame names
are cited by their exact PDU names; §03 identifier names are cited by their
`tag` values; §04 emission-control IDs are cited where a control gap is the
root cause.

Severity judgments follow the four-level vocabulary (critical / high / medium /
low) with justification. Where multiple CVEs belong to a family, the family
entry cites all canonical CVEs. Historical entries that have no realistic modern
exploitation path are rated low.

---

## Attack index

| ID | Name | Class | First disclosed | Severity |
|---|---|---|---|---|
| `knob` | KNOB — Key Negotiation of Bluetooth | key-recovery / downgrade | 2019-08 | high |
| `bias` | BIAS — Bluetooth Impersonation AttackS | impersonation / pair-bypass | 2020-05 | high |
| `ble-legacy-tk-recovery` | BLE Legacy TK Brute-Force | key-recovery | 2013-08 | medium |
| `blueborne` | BlueBorne multi-vector stack compromise | firmware-compromise / dos | 2017-09 | critical |
| `bleedingtooth` | BleedingTooth — Linux BlueZ L2CAP/HCI | firmware-compromise | 2020-10 | high |
| `braktooth` | BrakTooth — LMP parsing across 13 SoCs | dos / firmware-compromise | 2021-08 | high |
| `sweyntooth` | SweynTooth — BLE LL parsing across 11 SoCs | dos / firmware-compromise | 2020-02 | high |
| `injectable` | InjectaBLE — traffic injection into live BLE connections | spoof / replay | 2021-06 | high |
| `rpa-cross-payload-correlation` | RPA Cross-Payload Correlation Tracking | tracking | 2019-06 | medium |
| `findmy-anon-tracking` | Find-My Observer-Side De-anonymization | tracking | 2021-06 | medium |
| `airtag-stalking` | AirTag Non-Consensual Tracking | tracking | 2022-06 | high |
| `bluffs` | BLUFFS — BR/EDR Session Forward/Future Secrecy Failure | key-recovery / downgrade | 2023-11 | high |
| `btlejack` | BTLEJack — BLE Connection Sniffing and Hijacking | eavesdrop / spoof | 2018-08 | medium |
| `e0-cipher-deprecated` | E0 Stream Cipher — Deprecated BR/EDR Encryption | key-recovery | 2000 (historical) | low |
| `bluesnarf-bluejack-historical` | BlueSnarf / BlueJack OBEX Abuse | eavesdrop | 2003 (historical) | low |

---

## KNOB — Key Negotiation of Bluetooth — `knob`

**Class.** key-recovery; downgrade.

**Severity.** High — an unauthenticated attacker in radio range can reduce
session-key entropy to 1 byte before pairing completes, then brute-force the
key in real time with commodity hardware. The vulnerability is in the Core
specification itself, not a vendor implementation bug, so it affected every
shipping BR/EDR device prior to firmware patches applying the Bluetooth SIG's
2019 errata.

**First disclosed.** 2019-08-14, USENIX Security '19, by Daniele Antonioli,
Nils Ole Tippenhauer, and Kasper B. Rasmussen. `[ref:antonioli2019knob]`

**Affected revisions.** All Bluetooth Core revisions prior to the SIG's
2019-08-14 security notice. The underlying negotiation mechanism (`LMP_encryption_key_size_req`) was introduced in Core 1.0B and was unmodified
through Core 5.1. The SIG errata applied to Core 5.1 and required a minimum
key length of 7 octets; individual vendors were expected to patch firmware
accordingly.

**Preconditions.**

- The attacker must be within radio range of both the initiator and responder
  during BR/EDR link establishment (the window between `LMP_io_capability_req`
  and `LMP_setup_complete`).
- The attacker requires the ability to inject LMP PDUs — specifically to
  replace the `LMP_encryption_key_size_req` value from both directions with a
  request for 1-octet entropy. This requires a capable BT sniffer/injector or
  a software-defined radio platform with real-time baseband processing.
- The attacker does not need any prior pairing credential or knowledge of the
  link key.

**Technique.**

The BR/EDR key negotiation protocol allows the two ends to negotiate down the
entropy of the session encryption key through the LMP `LMP_encryption_key_size_req` PDU (Core 5.4 Vol 2 Part C §4.2.12) `[ref:bt-core-5-4]`. Either
peer proposes a key size (1–16 bytes); the other accepts or proposes a lower
value. The final key is derived from the link key using the E3 algorithm
truncated to the negotiated size. The Core specification, prior to the 2019
errata, set no mandatory minimum for the negotiated entropy — vendors
defaulted to accepting whatever the peer proposed, including 1 byte.

Antonioli et al. demonstrated that a man-in-the-middle positioned on the RF
path can silently rewrite `LMP_encryption_key_size_req` PDUs from both
directions to propose 1 byte, causing both peers to believe the other peer
demanded low entropy `[ref:antonioli2019knob]`. The resulting session key has
only 2^8 = 256 possible values; the attacker brute-forces it in under a second
against captured ciphertext. The link-key (long-term credential) is never
recovered — only the per-session encryption key — but that is sufficient to
decrypt the entire session in real time.

This attack targets the LMP layer (Vol 2 Part C), which runs in the
controller and is not accessible to the host software stack. It therefore
bypasses all host-side authentication and encryption indicators; the BlueZ
stack, for example, reports the link as "encrypted" regardless of the
negotiated entropy `[ref:antonioli2019knob]`. The `bd-addr` identifier (§03)
of both peers is captured from FHS packets and CONNECT\_IND before the attack
window opens; tracking the connection is therefore trivial for the injecting
attacker.

The attack was combined with BIAS (see below) into a compound attack called
BLUR: KNOB reduces entropy, BIAS authenticates impersonating the victim, and
the combined attacker has a fully authenticated session with 1-byte key
entropy.

**Impact.**

Full decryption of the session in real time. All SCO (voice) and ACL (data)
traffic exchanged after key negotiation is recoverable. Long-term link keys are
not compromised, but forward secrecy is nonexistent once the session key is
recovered — the attacker also possesses all prior ciphertext they captured.
Confidentiality: total (for the intercepted session). Privacy: total (device
identity already visible from BD_ADDR in the clear).

**Detection signature.**

An analyst monitoring the 32 BR/EDR inquiry-scan frequencies and piconet hop
sequences can look for concurrent injection-capable radio activity: duplicate
PDUs on the same time slot, or key-size negotiate PDUs that descend to a value
below the vendor-established minimum (typically 7+ in post-patch firmware).
Host-side detection is unreliable because the LMP layer is below HCI; a kernel
Bluetooth log that reports "encryption on" does not confirm adequate key
entropy. See operational rule `BT-PERSISTENT-NAMED-IN-SL1` for related
baseline persistence anomalies that may indicate a rogue BR/EDR device in
range; KNOB injection itself requires dedicated protocol analysis beyond
commodity Bluetooth scanning.

**Real-world reports.**

The SIG issued Bluetooth SIG Security Notice BT-2019-04 on 2019-08-14.
Intel, Qualcomm, Broadcom, Apple, Microsoft, and Google all issued vendor
advisories. The Android Security Bulletin for 2019-10 included CVE-2019-9506
(CVSS 8.1). No confirmed in-the-wild exploits were publicly disclosed by 2025,
though the tooling complexity is within reach of a well-resourced adversary
with appropriate radio hardware.

**Defenses.**

Enforce a minimum encryption key size of 7 octets at the HCI level
(`HCI_Write_Simple_Pairing_Mode` cannot enforce this directly, but the SIG's
post-2019 guidance requires vendors to reject `LMP_encryption_key_size_req`
below 7 bytes). Migrate to LE Secure Connections (LESC) where the pairing
architecture does not use the vulnerable LMP key-size negotiation. See
§06 defense entries: `enforce-min-key-entropy`, `prefer-lesc-pairing`.

---

## BIAS — Bluetooth Impersonation AttackS — `bias`

**Class.** impersonation; pair-bypass.

**Severity.** High — an attacker who has previously observed or captured a
victim device's BR/EDR BD_ADDR can impersonate it to a bonded peer without
knowing the long-term link key, bypassing the mutual authentication property
of the Secure Authentication procedure.

**First disclosed.** 2020-05-18, IEEE S&P 2020, by Daniele Antonioli, Nils Ole
Tippenhauer, and Kasper Rasmussen. `[ref:antonioli2020bias]`

**Affected revisions.** All Bluetooth Core revisions through Core 5.2. The
vulnerability lies in the Secure Authentication procedure (Core Vol 2 Part H
§4.2) and the lack of mandatory mutual authentication in Secure Connection mode.
The SIG issued errata requiring mutual authentication; vendors applied firmware
patches through 2020.

**Preconditions.**

- The attacker knows the BD_ADDR of a target device (available from any
  prior passive inquiry scan observation; see `bd-addr` in §03).
- The attacker can present that BD_ADDR to a bonded peer during a new
  connection attempt (impersonation requires transmitting).
- The bonded peer accepts the connection and initiates the role-switch or
  pairing step without enforcing mutual challenge-response.
- A legacy pairing bond exists between the two target devices (the attack
  exploits how legacy link keys are reused in Secure Connection mode
  without re-establishing mutual authentication).

**Technique.**

BR/EDR Secure Authentication uses a challenge-response scheme built on the
`LMP_au_rand` / `LMP_sres` PDU pair. In Secure Connections mode (Core 5.0+),
both peers should perform mutual authentication — each challenges the other.
Antonioli et al. found that the specification did not mandate this mutual
challenge in every role combination: a device acting as the master could
authenticate the slave without the slave needing to authenticate the master,
and vice versa `[ref:antonioli2020bias]`. The attacker exploits this by
initiating a connection as the impersonated device (spoofing its BD_ADDR)
and then manipulating the role so that only the direction where the attacker
holds no key material requires authentication from the other side — but that
authentication is satisfied by the legitimate (impersonated) device being
tricked into completing the challenge.

Six distinct BIAS attack variants are described covering combinations of
Central/Peripheral role, Secure Connections mode versus legacy, and master/slave
role switch. In several variants, the attacker completes a full authenticated
session without possessing the link key. The KNOB + BIAS combination (BLUR)
is the most capable: KNOB reduces key entropy so the attacker can brute-force
it; BIAS then authenticates a follow-on session impersonating the victim.

The `bd-addr` identifier (§03) is the sole prerequisite credential — it is
permanently disclosed in FHS packets on every inquiry response. The
`discoverable-mode-control` gap (§04) means that most consumer headsets and
keyboards remain discoverable indefinitely, providing a continuous BD_ADDR
harvesting window for a future BIAS attack.

**Impact.**

Successful impersonation allows the attacker to receive data streams intended
for the victim (audio, HID keystrokes), inject data, or gain access to GATT
services protected only by "bonding is required" (which BIAS satisfies without
the true long-term key). Confidentiality: partial (depends on which services
are exposed post-bonding). Integrity: partial (attacker can inject as the
impersonated peer). Privacy: partial (attacker learns what the victim device
was bonded to).

**Detection signature.**

Active BIAS requires the attacker to transmit with the victim's BD_ADDR —
two simultaneous signals advertising or paging with the same BD_ADDR would
be detectable with dual-receiver correlation. Passive pre-collection of
BD_ADDR is invisible (see `BT-PERSISTENT-NAMED-IN-SL1` for persistent
BR/EDR emitters whose BD_ADDR should appear in an approved-device register).
Post-attack, a host may see unexpected disconnection events or authentication
errors if the impersonation fails mid-stream.

**Real-world reports.**

SIG Security Notice BT-2020-00002 issued 2020-05-18. All major platform
vendors (Apple, Google, Intel, Qualcomm) released patches. CVE-2020-10135
was assigned; Android Security Bulletin 2020-06 included the fix. No
confirmed public in-the-wild exploit by 2025.

**Defenses.**

Enforce mutual Secure Authentication in both role directions. Apply SIG
errata for Core 5.2 requiring mandatory mutual authentication in Secure
Connections mode. Migrate to LE Secure Connections (ECDH-based; not
susceptible to BIAS). See §06: `enforce-mutual-auth`, `prefer-lesc-pairing`.

---

## BLE Legacy TK Brute-Force — `ble-legacy-tk-recovery`

**Class.** key-recovery.

**Severity.** Medium — passive capture of the LE Legacy pairing exchange, followed
by offline brute-force of the Temporary Key, recovers the session Long-Term Key.
Modern platforms have largely migrated to LE Secure Connections (LESC/SC), so
exposure is limited to devices still using LE Legacy pairing (Core 4.0 through
4.1 without SC, and any device that negotiates down to Legacy due to limited
IO capability).

**First disclosed.** 2013-08-12, USENIX WOOT '13, by Mike Ryan, with the
release of the `crackle` tool. `[ref:ryan2013ble]`

**Affected revisions.** Bluetooth Core 4.0 (LE Legacy pairing, 2010) and
Core 4.1. Core 4.2 introduced LE Secure Connections (LESC), which is not
vulnerable to this attack when used. However, devices that negotiate IO
capability as `NoInputNoOutput` on both sides will fall back to Just Works
— a degenerate Legacy pairing mode with TK = 0 — even when both devices
support LESC, because LESC with NoInputNoOutput+NoInputNoOutput provides no
MITM protection either. The TK=0 case is an instant brute-force (no brute
force required at all).

**Preconditions.**

- The attacker must passively capture the full LE Legacy pairing exchange,
  which occurs over the SMP channel (L2CAP CID 0x0006): at minimum the
  `Pairing_Request`, `Pairing_Response`, `Pairing_Confirm`, and
  `Pairing_Random` PDUs from both sides.
- For Passkey Entry, the attacker must capture the pairing exchange but
  need not observe the six-digit passkey entry; the TK space is only
  10^6 = 1,000,000 values.
- For Just Works pairing, TK = 0; no brute force is required.
- The attacker must also capture the subsequent encrypted link traffic
  to decrypt using the recovered session key.
- All of this traffic flows on the three fixed advertising channels
  (37/38/39) during pairing, plus the data channel after CONNECT\_IND
  is observed (the `CONNECT_IND` PDU in §02 provides the channel map
  and hop sequence needed to follow the connection).

**Technique.**

LE Legacy pairing (SMP, Core Vol 3 Part H §2.3.5) derives session keys
using a Temporary Key (TK) that is either 0 (Just Works), a 6-digit
decimal passkey (10^6 values), or an out-of-band value `[ref:bt-core-5-4]`.
The TK is used in the `s1()` confirmation function to produce the STK
(Short-Term Key), which encrypts the link while the LTK is exchanged.

Ryan demonstrated that the entire TK space is small enough to enumerate in
seconds on commodity hardware `[ref:ryan2013ble]`. Given the captured
`Pairing_Confirm` and `Pairing_Random` values from both sides, the attacker
iterates over all possible TK values and checks each against the confirmation
equation. Recovery of TK yields the STK, which decrypts the key-distribution
phase. The distributed LTK can then decrypt any future reconnection that
uses that LTK — unless the LTK is rotated (which most devices do not do).

The `SMP Pairing Feature Exchange` PDU (§02) carries the `AuthReq` byte with
the SC bit clear for Legacy pairing; a passive observer can identify Legacy
pairing in progress and begin targeted capture. The `le-local-name` (§03)
in the `ADV_IND` or `SCAN_RSP` identifies the device type, further enabling
targeted attack.

**Impact.**

Full recovery of the LTK for the pairing session. The attacker can decrypt
all subsequent connections using that LTK until the device re-pairs. GATT
attribute data (health sensor readings, device configuration), RFCOMM serial
streams, and HID keystrokes are all exposed. Confidentiality: total (for
the captured session and all future sessions using the same LTK). Privacy:
total (device identity and all bonded profile data recovered).

**Detection signature.**

A passive monitor detecting active Legacy pairing (SMP `Pairing_Request` with
SC bit clear in `AuthReq`) should flag this as a downgrade-risk event, especially
when the IO capability in the `SMP Pairing Feature Exchange` resolves to
Just Works (NoInputNoOutput on one or both sides). See operational rule
`BT-MEDICAL-DEVICE` — medical devices commonly use Legacy pairing with
NoInputNoOutput IO capability, making this attack directly applicable to
clinical-grade data.

**Real-world reports.**

No confirmed mass-exploitation in the wild; the attack is well-known in
research and used in point-to-point assessments. Devices with fixed six-digit
passkeys (printed on the device or derivable from model number) are the
highest-risk population. The `crackle` tool released by Ryan remains publicly
available and functional against Legacy pairing captures.

**Defenses.**

Mandate LE Secure Connections (LESC) where available; reject Legacy pairing
fallback at the application level. For devices with NoInputNoOutput
IO capability that cannot use LESC with authentication, use OOB (Out-of-Band)
pairing with a secure channel. Ensure LTKs are not reused across pairing
sessions. See §06: `prefer-lesc-pairing`, `reject-legacy-pairing-fallback`.

---

## BlueBorne — `blueborne`

**Class.** firmware-compromise; dos.

**Severity.** Critical — several BlueBorne CVEs allow unauthenticated remote
code execution with kernel-level privilege on devices that have Bluetooth enabled
but are not in discoverable mode and have no active pairing in progress. No user
interaction is required. The attacker needs only to know the target's BD_ADDR
(available from any prior passive scan).

**First disclosed.** 2017-09-12, Armis Labs, by Ben Seri and Gregory
Vishnepolsky. `[ref:seri2017blueborne]`

**Affected revisions.** Affects implementations across Core versions (the
vulnerabilities are in OS-level protocol stacks, not the Core specification
itself). Affected platforms at disclosure: Android (CVE-2017-0781,
CVE-2017-0782, CVE-2017-0783, CVE-2017-0785), Linux BlueZ (CVE-2017-1000250,
CVE-2017-1000251), Windows (CVE-2017-8628), and iOS (CVE-2017-14315, patched
before public disclosure in iOS 10). Not an issue in the Bluetooth Core
specification; the defects are implementation bugs in how each OS stack
parses Bluetooth protocol PDUs.

**Preconditions.**

- The target device has Bluetooth enabled (does not need to be discoverable).
- The attacker has obtained the target's BD_ADDR (through prior scan, or in
  some cases from nearby beacons, or from published device databases for known
  model/MAC OUI combinations).
- No pairing, no user interaction, no notification is required on the target.
- For Linux CVE-2017-1000251 (RCE via L2CAP SDP): the attacker is within
  BR/EDR radio range, typically 10 m for Class 2 devices.

**Technique.**

BlueBorne is a collection of eight separately disclosed CVEs across four
platforms, unified by the theme that each operating system's Bluetooth stack
failed to validate protocol PDU lengths or types before dereferencing
attacker-controlled data `[ref:seri2017blueborne]`. The canonical remote-code
execution path on Linux exploits CVE-2017-1000251 (Linux kernel BlueZ
L2CAP stack buffer overflow): the attacker sends a malformed L2CAP
configuration response PDU after initiating an L2CAP signaling channel
(CID 0x0001, the BR/EDR signaling channel defined in Core Vol 3 Part A §3.1,
described in §02 as the `L2CAP Basic Frame`). The overflowed stack region
contains kernel return addresses; a crafted overflow achieves RCE at ring 0
without any kernel ASLR bypass on non-PIE kernels of the era.

On Android, CVE-2017-0781 is a heap overflow in the BNEP (Bluetooth Network
Encapsulation Protocol) implementation triggered via a BNEP control command;
CVE-2017-0785 is an information leak via SDP that discloses stack layout to
assist RCE. The Android attack chain combines the info leak (CVE-2017-0785)
with the heap overflow (CVE-2017-0781) to achieve reliable RCE.

On Windows, CVE-2017-8628 is an L2CAP PDU handling bug that enables MiTM;
it is lower severity than the Linux and Android paths.

The critical operational implication is that none of these attacks require
the device to be in discoverable mode or have Bluetooth pairing open.
The attacker uses the `bd-addr` identifier (§03) — available from a prior
passive scan when the device was discoverable, or from any cached device
database — to page the device directly. The `non-discoverable-mode` control
(§04) does not protect against BlueBorne because page attempts succeed even
to non-discoverable devices when the BD_ADDR is known.

**Impact.**

On unpatched Linux and Android hosts: unauthenticated root/kernel code
execution. Attacker can install persistent malware, access all local data,
proxy network traffic through the victim device, or pivot to connected
networks. Confidentiality: total. Integrity: total. Availability: total.
Privacy: total (all device data accessible).

**Detection signature.**

A Bluetooth monitor with protocol-level visibility can look for unexpected
L2CAP configuration response or BNEP control PDUs arriving from a peer that
has not completed normal SDP service discovery. More practically, host-based
IDS can detect unexpected Bluetooth connection attempts from unknown BD_ADDRs
followed by anomalous kernel behavior. See operational rule
`BT-PERSISTENT-NAMED-IN-SL1` for registered device auditing — BlueBorne
targets are devices with Bluetooth enabled, not only discoverable ones, so
the approved-device register is the primary control gap.

**Real-world reports.**

Armis released a coordinated disclosure with all major vendors. Android
Security Bulletins from 2017-09 and 2017-10 patched the Android CVEs.
Linux kernel patches were merged August 2017 (BlueZ patches via Greg
Kroah-Hartman). Microsoft issued MS17-025 / CVE-2017-8628 in October 2017.
Armis reported approximately 5.3 billion devices were initially affected.
In-the-wild exploitation was not publicly confirmed prior to patches being
available; however, proof-of-concept code was released publicly in 2018,
making the attack accessible to motivated adversaries against unpatched
devices.

**Defenses.**

Apply firmware and OS patches — this is the only complete mitigation.
Enforcing Bluetooth enable-on-demand policy (disable Bluetooth when not
in active use) reduces the attack window. BD_ADDR enumeration controls
(reducing discoverability frequency) reduce the attacker's ability to
pre-collect addresses, though this is not a complete defense since page
can succeed to non-discoverable devices. See §06: `apply-bt-security-patches`,
`enforce-bt-enable-on-demand`, `hci-access-control`.

---

## BleedingTooth — Linux BlueZ L2CAP/HCI — `bleedingtooth`

**Class.** firmware-compromise.

**Severity.** High — CVE-2020-12351 allows an unauthenticated attacker within
BR/EDR range to achieve kernel-level code execution on Linux hosts running
BlueZ via a type-confusion vulnerability in the A2MP (Advanced Audio Distribution
Multicast Protocol) L2CAP implementation. Lower-severity companion CVEs
enable information leakage to assist exploitation.

**First disclosed.** 2020-10-13 (public), by Andy Nguyen (Google Project Zero).
Intel Security Advisory INTEL-SA-00435 coordinated the vendor disclosure.
`[ref:nguyen2020bleedingtooth]`

**Affected revisions.** Linux kernel Bluetooth subsystem (BlueZ) prior to
kernel 5.9 (for CVE-2020-12351); specific sub-version ranges for
CVE-2020-12352 and CVE-2020-24490. Not a Core specification defect — these
are Linux kernel implementation bugs.

**CVEs covered.**

- CVE-2020-12351: A2MP L2CAP type confusion — `l2cap_data_channel()` in
  `net/bluetooth/l2cap_core.c` mishandles channel type for A2MP channels
  (PSM 0x0003 in A2MP context), allowing an attacker to reuse a freed
  memory region and achieve type confusion leading to heap spray / RCE.
- CVE-2020-12352: Stack information leak via A2MP `l2cap_parse_conf_req`
  — uninitialized stack bytes are returned to the attacker, leaking kernel
  ASLR / stack layout. This assists the RCE chain in CVE-2020-12351.
- CVE-2020-24490: HCI Extended Advertising event handling heap overflow —
  a crafted LE Extended Advertising Report with overlong payload triggers
  a heap overflow in `hci_le_ext_adv_report_evt()`. Requires BR/EDR +
  LE dual-mode with Extended Advertising (Core 5.0+) and a rogue
  advertising device transmitting a malformed AUX\_ADV\_IND.

**Preconditions.**

- **CVE-2020-12351/12352:** BR/EDR radio range; target is a Linux host with
  BlueZ before kernel 5.9 with Bluetooth enabled. Attacker must know the
  target's BD_ADDR. A2MP channel establishment is possible after connecting
  as a BR/EDR peer.
- **CVE-2020-24490:** Target is a Linux host with BlueZ with Extended
  Advertising reception enabled (Core 5.0+ LE stack). Attacker transmits a
  malformed extended advertising PDU (`AUX_ADV_IND`/`AUX_CHAIN_IND` with
  overlong payload) — no prior connection required; passive reception of the
  malformed frame triggers the overflow.

**Technique.**

For CVE-2020-12351, Nguyen identified that the Linux A2MP (A2MP is the
Advanced Audio Distribution Architecture Multipoint protocol, a BR/EDR
extension for multi-endpoint audio) implementation in `l2cap_data_channel()`
accepts L2CAP SDUs addressed to channel type A2MP over regular L2CAP
connections without verifying that the connection was established as an A2MP
channel `[ref:nguyen2020bleedingtooth]`. The type confusion allows
attacker-controlled data to be treated as a valid A2MP structure and
subsequently processed by code paths that dereference function pointers stored
in the reused memory region. Combined with the ASLR-defeating information
leak in CVE-2020-12352, a reliable RCE chain was demonstrated.

CVE-2020-24490 targets the LE path. The `hci_le_ext_adv_report_evt()`
handler processes Extended Advertising Reports delivered via HCI Event Packet
(code 0x3E, LE Meta subevent 0x0D, described in §02: HCI Event Packet). The
handler computes the buffer size based on the controller-reported data length
field and copies the advertising data. A crafted HCI event packet from a
rogue Bluetooth controller (or a malformed `AUX_ADV_IND` that the host's
controller passes up without length validation) triggers the overflow.

**Impact.**

CVE-2020-12351: kernel-level code execution, equivalent to BlueBorne's Linux
CVE-2017-1000251. Confidentiality: total. Integrity: total. Availability:
total.
CVE-2020-12352: information leakage only. Confidentiality: partial.
CVE-2020-24490: heap overflow; exploitation potential depends on kernel
configuration; DoS at minimum. Availability: total (crash); Integrity: partial.

**Detection signature.**

For CVE-2020-12351: anomalous A2MP-addressed L2CAP SDUs arriving before A2MP
channel establishment would be visible to a protocol-aware host monitor.
For CVE-2020-24490: malformed extended advertising PDUs with lengths exceeding
the Extended Advertising specification limits (maximum 1650 bytes total across
the chain; see §02, AUX\_CHAIN\_IND) would be detectable by a receiver
validating payload bounds before passing to the host. Standard Bluetooth
scanning infrastructure (e.g., see `BT-PERSISTENT-RANDOM-IN-SL1` for rogue
LE emitter detection) does not catch this without protocol-level payload
validation.

**Real-world reports.**

Linux kernel patches were merged for 5.9 (and backported). Intel published
INTEL-SA-00435 on 2020-10-13. Major Linux distribution vendors (Red Hat,
Debian, Ubuntu) issued errata within days. No confirmed public in-the-wild
exploitation prior to 2025, though PoC code was released.

**Defenses.**

Apply Linux kernel patches (kernel >= 5.9 or distro backports). Disable A2MP
support if not required (BlueZ can be compiled without A2MP). Enforce Bluetooth
enable-on-demand. See §06: `apply-bt-security-patches`, `enforce-bt-enable-on-demand`.

---

## BrakTooth — LMP Parsing Across 13 SoCs — `braktooth`

**Class.** dos; firmware-compromise.

**Severity.** High — BrakTooth covers 16 CVEs across 13 commercial Bluetooth
SoC families. Several CVEs enable denial-of-service (chip reset / firmware
crash) with no authentication and within standard BR/EDR radio range;
at least two (ESP32 CVEs) enable arbitrary code execution in the controller
firmware.

**First disclosed.** 2021-08-31, ASSET Research Group, Singapore University
of Technology and Design (SUTD), by Matheus E. Garbelini, Sudipta
Chattopadhyay, and Chundong Wang. `[ref:garbelini2021braktooth]`

**Affected revisions.** Not a Core specification defect but widespread vendor
implementation bugs in how LMP PDUs are parsed. Affected SoC families include
(at disclosure): Espressif ESP32, Infineon (Cypress) CYW920819, Qualcomm
WCN3990/WCN3998, Silicon Labs BGSPI13P22, Texas Instruments CC2564C, Intel
AX200/AX201/9560/9260/8265/8260/3168/7265, Zephyr BT-HOST (open-source stack),
and others. The full vendor list and CVE assignments are documented in the
BrakTooth public disclosure `[ref:garbelini2021braktooth]`.

**Preconditions.**

- BR/EDR radio range.
- The attacker must initiate an LMP-level exchange — this requires completing
  basic page/connection setup to reach the LMP state machine.
- No pairing credential required; LMP signaling is pre-authentication.
- An LMP fuzzer or modified Bluetooth controller firmware capable of injecting
  non-standard LMP PDU sequences.

**Technique.**

LMP (Link Manager Protocol, Core Vol 2 Part C) is the controller-to-controller
signaling protocol that manages authentication, encryption key negotiation,
feature exchange, and role switching `[ref:bt-core-5-4]`. It runs below HCI
and is not accessible to host software. BrakTooth demonstrated that many SoC
vendors failed to validate PDU lengths, PDU type combinations, and state
machine ordering in their LMP implementations, even when the Core specification
defined correct behavior `[ref:garbelini2021braktooth]`.

Selected high-impact BrakTooth CVEs:

- **CVE-2021-28139** (ESP32): Out-of-bounds write in ESP32 LMP `LMP_feature_req`
  handling — attacker sends a crafted `LMP_feature_req` PDU with extended
  byte beyond the LMP packet boundary; achieves arbitrary code execution
  in the controller firmware (i.e., not just a host crash but a controller
  RCE).
- **CVE-2021-28136** (ESP32): `LMP_feature_req` invalid opcode causes firmware
  crash / reboot loop.
- **CVE-2021-34144** (Intel AX200): Truncated `LMP_name_req` response causes
  crash; host-side BlueZ reports the link as dropped.
- **Infineon/Cypress CYW920819:** Multiple invalid LMP PDU sequences cause
  deadlock requiring hardware reset.

The attack window is the LMP negotiation phase: immediately after a connection
is established (post-paging) but before any encryption or pairing. This is
the same phase targeted by KNOB, making BrakTooth and KNOB complementary
threats in the same protocol window. The `bd-addr` identifier (§03) of a
target device is sufficient to initiate the attack (page the device, reach
LMP, send crafted PDUs).

**Impact.**

For DoS CVEs: target device Bluetooth stack crashes, freezes, or requires
power-cycle; other RF functionality continues. For ESP32 controller RCE: the
controller firmware is compromised — all Bluetooth traffic processed by that
controller is attacker-accessible, and the compromise persists until firmware
reflash. Availability: total (for DoS variants). Integrity: total (for RCE
variants). Confidentiality: total (for RCE variants — controller has access
to all plaintext before encryption).

**Detection signature.**

Abnormal LMP PDU sequences — PDUs in unexpected states, overlength PDUs, or
PDUs with illegal opcode values — would be visible to a monitoring device
with LMP-level protocol analysis capability. Commodity Bluetooth scanners
do not reach this layer. Host-side indicators include unexpected HCI
disconnection events (Event Code 0x05) from previously stable BR/EDR
connections, possibly with a reason code indicating controller error. See
operational rule `BT-PERSISTENT-NAMED-IN-SL1` — a controller that is
repeatedly crashing would show as a disappearing-and-reappearing named device.

**Real-world reports.**

SUTD coordinated with all affected vendors; patches were released between
August 2021 and early 2022. CVE-2021-28139 (ESP32 RCE) received CVSS 8.8.
The ESP32 is widely deployed in IoT devices — smart home products, industrial
sensors, automotive accessories — making the attack surface broad. No confirmed
in-the-wild exploitation by 2025; however, the research group published
open-source BrakTooth PoC tooling.

**Defenses.**

Apply vendor firmware updates. Disable page scan (non-discoverable mode) for
devices that do not require incoming BR/EDR connections — this raises the bar
by requiring the attacker to already know the BD_ADDR and succeed in paging
a non-discoverable device. Segment high-value BR/EDR devices (audio bridges,
industrial controllers) from general-purpose networks. See §06:
`apply-bt-security-patches`, `enforce-bt-enable-on-demand`.

---

## SweynTooth — BLE Link Layer Parsing Across 11 SoCs — `sweyntooth`

**Class.** dos; firmware-compromise.

**Severity.** High — SweynTooth covers 12 CVEs across 11 BLE SoC families from
major vendors (Cypress/Infineon, NXP, Texas Instruments, Microchip, STMicro,
Telink Semiconductor, Dialog Semiconductor). Several CVEs enable crash/reboot
of the affected device; the Telink `live-lock` variant causes an unrecoverable
freeze requiring physical power-cycle. The medical device sector is particularly
exposed: glucose monitors, pulse oximeters, and implantable device programmers
have used affected SoCs.

**First disclosed.** 2020-02-28, ASSET Research Group, SUTD, by Matheus E.
Garbelini, Chundong Wang, Sudipta Chattopadhyay, Sumei Sun, and Ernest
Kurniawan. `[ref:garbelini2020sweyntooth]`

**Affected revisions.** BLE Link Layer implementations in 11 SoC families;
not a Core specification defect. Affected SoCs include: Texas Instruments
CC2640R2, NXP KW41Z, Dialog DA14580/585/586, Microchip ATSAMB11, STMicro
BlueNRG-1/2, Telink TLSR8258, Cypress (Infineon) PSoC 4/6 BLE, Silabs EFR32
BG, and others.

**Preconditions.**

- BLE radio range (standard LE 1M PHY range; typically up to 100 m with
  directional antennas).
- No prior connection or pairing required for most variants — the attacker
  sends crafted advertising-phase or connection-establishment PDUs.
- Commodity BLE hardware (e.g., Nordic Semiconductor nRF52840) can generate
  the malformed PDUs required.

**Technique.**

The LE Link Layer (Core Vol 6 Part B) defines precise state machine rules
for PDU sequencing, PDU lengths, and field values `[ref:bt-core-5-4]`.
SweynTooth documented that affected SoC firmware parsers did not validate
a range of boundary conditions `[ref:garbelini2020sweyntooth]`:

- **Invalid LL length** (multiple vendors): `LE Data channel PDU` (§02)
  with a Length field below the minimum valid value (e.g., 0 for a PDU
  type that requires CtrData) causes a heap underread or assertion failure.
- **Truncated L2CAP fragment** (NXP KW41Z, CVE-2019-17520): A data PDU
  with LLID=0b11 (L2CAP start) and an advertised L2CAP payload length
  shorter than the actual L2CAP header causes a length mismatch; the
  L2CAP reassembly code over-reads the buffer.
- **Key size overflow** (Telink, CVE-2019-17519): A crafted `LL_ENC_REQ`
  with a key size field value of zero overflows integer arithmetic in the
  key derivation function, causing stack corruption.
- **Consecutive feature requests** (Cypress PSoC, CVE-2019-17522): Sending
  two `LL_FEATURE_REQ` PDUs without an intervening response triggers an
  unexpected state in the link-layer state machine, crashing the BLE stack.
- **Live-lock** (Telink TLSR8258, CVE-2019-17517): A crafted `CONNECT_IND`
  with zero `WinSize` causes the link layer to enter a loop waiting for a
  transmit window that never opens, effectively freezing all BLE activity.

The `CONNECT_IND` PDU (§02) is a key attack entry point for several variants
because its LLData fields (WinSize, WinOffset, Interval, Timeout, ChM, Hop)
are parsed by the controller immediately upon receipt and before any
authentication. The `le-rpa-enable` control (§04) does not protect against
this: even with RPA rotation, the device still processes `CONNECT_IND`.

**Impact.**

For DoS CVEs: denial of service to the BLE stack; in medical device contexts,
this may interrupt data telemetry from a CGM or cause an infusion pump to
lose its BLE programming interface. For RCE-capable CVEs (limited): controller
firmware compromise. Availability: total for affected devices. Confidentiality:
total for RCE variants. Integrity: partial (attacker can prevent data delivery
but cannot modify in-flight data on uncompromised devices).

**Detection signature.**

A passive BLE monitor can flag `CONNECT_IND` PDUs with out-of-spec LLData
values (WinSize=0, Interval outside spec range, ChM with no valid channels).
This requires protocol-level decoding beyond basic advertising-channel
scanning. In operational terms, a device that regularly drops from BLE
connectivity and re-advertises may indicate SweynTooth targeting. See
operational rule `BT-MEDICAL-DEVICE` — medical BLE devices should be tracked
in the asset register, and unexpected connectivity interruptions should be
investigated.

**Real-world reports.**

The U.S. FDA issued a safety communication in May 2020 noting that medical
devices using affected SoCs may be vulnerable to SweynTooth. Multiple medical
device manufacturers issued advisories. No confirmed patient-harm events were
attributed to SweynTooth exploitation by 2025. Several IoT device vendors
(smart locks, building automation) also shipped affected SoCs.

**Defenses.**

Apply SoC firmware updates from each vendor. Implement physical isolation for
BLE medical devices in clinical environments (attacker proximity controls).
Maintain a BLE device inventory (see `BT-MEDICAL-DEVICE` operational baseline)
to identify affected SoC models. See §06: `apply-bt-security-patches`,
`segment-ble-medical-devices`.

---

## InjectaBLE — Traffic Injection Into Live BLE Connections — `injectable`

**Class.** spoof; replay.

**Severity.** High — InjectaBLE enables an attacker who has passively observed
the establishment of a BLE connection to inject arbitrary traffic into that
connection from either the Central or Peripheral role, without knowing any key
material, as long as the connection is unencrypted or the injected packets are
plausible LL Control PDUs. Encrypted connections require key material for
payload injection but connection-layer injection (e.g., disconnection) is
still possible.

**First disclosed.** 2021-06-21, IEEE/IFIP DSN 2021, by Romain Cayre, Florent
Galtier, Guillaume Auriol, Vincent Nicomette, Mohamed Kaaniche, and Geraldine
Marconato. `[ref:cayre2021injectable]`

**Affected revisions.** Affects all BLE LE 1M PHY connections that use Channel
Selection Algorithm #1 (the original hop algorithm, Core Vol 6 Part B §4.5.8).
Channel Selection Algorithm #2 (CSA#2, introduced in Core 5.0) has stronger
unpredictability properties but InjectaBLE's authors demonstrate that CSA#2
connections are still injectable with modified techniques. Practical impact
is broadest on pre-Core-5.0 devices and any Core 5.0+ device that negotiates
CSA#1.

**Preconditions.**

- The attacker must passively observe the `CONNECT_IND` PDU (§02) that
  establishes the target connection. `CONNECT_IND` carries the Access Address
  (AA), CRCInit, channel map (ChM), hop increment (Hop), sleep clock accuracy
  (SCA), and timing parameters — all the information needed to follow the
  connection and inject at the correct time.
- A low-latency, tunable BLE transceiver (e.g., HackRF, USRP, or Nordic
  nRF52840 with modified firmware) capable of transmitting on the computed
  next channel within the connection interval.
- The connection must be ongoing at the time of injection.

**Technique.**

BLE connections after `CONNECT_IND` (§02) move from the three advertising
channels to a pseudo-random hop across 37 data channels `[ref:bt-core-5-4]`.
The hop sequence for CSA#1 is a linear feedback shift register computation
using the Hop field and unmapped channels from ChM. Given the `CONNECT_IND`
parameters, any observer can compute the next channel for any future
connection event `[ref:cayre2021injectable]`.

InjectaBLE's key insight is timing: a BLE connection event occurs at regular
intervals (connInterval); within each event, the Central transmits first, then
the Peripheral responds. An injector who predicts the next channel and the
next event timing can transmit a fake PDU to the Peripheral, impersonating
the Central. The PDU uses the session's Access Address (disclosed in
`CONNECT_IND`) and a valid CRC (computed using CRCInit, also disclosed in
`CONNECT_IND`). No session key is required for LL-layer PDU injection — only
the payload is encrypted.

For unencrypted connections (no LTK negotiated, or no `LL_ENC_REQ` issued),
the attacker can inject arbitrary L2CAP payloads — GATT write commands,
ATT requests, or RFCOMM data. For encrypted connections, the MIC
(Message Integrity Check, present when encrypted, see §02: LE Data channel
PDU) will cause the receiver to reject a fake payload, but LL Control PDUs
like `LL_TERMINATE_IND` (disconnect command) are still injectable because
they are processed before the host-side session state checks.

The `le-access-address` identifier (§03) — the session pseudonym carried in
`CONNECT_IND` — is the attacker's primary session tracking token; its
disclosure in cleartext on the advertising channel is a fundamental design
choice that InjectaBLE exploits.

**Impact.**

For unencrypted connections: arbitrary data injection into the active BLE
session; attacker can write GATT characteristics (modify device state, extract
buffered readings), send AT commands over RFCOMM, or replay prior traffic.
For encrypted connections: session disruption via `LL_TERMINATE_IND`
injection; persistent connection disruption (denial of service). Integrity:
total (for unencrypted). Availability: partial (encrypted connections can be
disconnected). Privacy: partial (attacker learns connection parameters).

**Detection signature.**

Duplicate transmissions on the same connection event slot — the legitimate
Central packet followed by a counterfeit Central packet — would be
detectable by a receiver monitoring the data channel with appropriate
timing. In practice this requires a protocol-level BLE analyzer that can
lock onto the data channel hop sequence. A passive monitor on advertising
channels can flag `CONNECT_IND` events involving known sensitive devices
(e.g., medical BLE devices identified via `BT-MEDICAL-DEVICE` operational
rule) as InjectaBLE-risk targets, triggering enhanced monitoring of
that device's connection.

**Real-world reports.**

No confirmed in-the-wild exploitation documented by 2025. The attack tooling
was released as open source by the DSN 2021 paper's authors. BLE medical
device security assessors have used InjectaBLE-derived techniques in
authorized penetration testing of clinical devices.

**Defenses.**

Enable LE Secure Connections with encryption for all data-bearing BLE
connections; this does not prevent disconnection injection but prevents
payload injection. Consider using `LL_START_ENC_REQ` immediately after
connection establishment. Monitor for unexpected `LL_TERMINATE_IND` events
in high-value connections (medical devices, industrial controllers). See
§06: `enforce-ble-link-encryption`, `monitor-ll-control-anomalies`.

---

## RPA Cross-Payload Correlation Tracking — `rpa-cross-payload-correlation`

**Class.** tracking.

**Severity.** Medium — the attack defeats the privacy goal of Resolvable Private
Address (RPA) rotation by correlating stable elements of the advertising
payload across address rotations, allowing a passive observer to maintain a
persistent track of a device through address changes without possessing the
Identity Resolving Key (IRK). No transmission is required; the attack is
entirely passive.

**First disclosed.** 2019-06-01 (approximate publication date), Privacy
Enhancing Technologies Symposium (PETs) 2019, by Johannes K. Becker, David
Li, and David Starobinski. `[ref:becker2019ble]`

**Affected revisions.** All Bluetooth Core versions with RPA support (Core 4.0
through 5.4) where advertising payload content is stable across RPA rotations.
The Core specification does not mandate payload rotation concurrent with
address rotation (`payload-rotation-discipline` in §04 lists this as a control
gap with "Nominal" effectiveness — no real-world rotation is enforced).

**Preconditions.**

- Passive BLE scan on channels 37/38/39.
- The target device uses RPA rotation (upper two bits of AdvA = 01 in
  `ADV_IND`) but does not rotate advertising payload content concurrently
  with the address.
- The device advertises stable AD structure elements: complete or shortened
  local name (AD type `0x09`), manufacturer-specific data (AD type `0xFF`)
  with model-specific fields, service UUIDs (AD type `0x02`/`0x03`), TX
  power level, or other fingerprinting elements.

**Technique.**

RPA rotation (Core Vol 6 Part B §10.7.2.2, 15-minute rotation interval
recommended) changes the 48-bit AdvA in `ADV_IND` on each rotation cycle
`[ref:bt-core-5-4]`. The privacy model assumes an observer without the IRK
cannot link the new address to the prior identity. Becker et al. demonstrated
that this assumption fails when the advertising payload contains stable,
device-specific data `[ref:becker2019ble]`.

The attack builds a fingerprint of the advertising payload for a device:
the complete set of AD structures, their ordering, and their values. When
the RPA rotates, the new `ADV_IND` frame carries a fresh AdvA but the same
payload fingerprint. A classifier trained on prior observations links the
new address to the known device identity.

Three correlation strategies are demonstrated: (1) exact payload match when
the payload is fully static, (2) partial match using stable fields such as
Manufacturer Specific Data Company ID and model-specific bytes, and (3)
timing-based correlation using the advertising interval and inter-packet
timing as a behavioral fingerprint.

The `le-local-name` (§03) is a particularly effective fingerprinting element
because device names are human-assigned and often unique within an
organization or household. The `le-manufacturer-data` (§03) field commonly
carries a Company ID plus device-specific serial or state bytes. The
`name-omission-policy` and `payload-rotation-discipline` controls in §04
are the relevant mitigations, both rated "Nominal" effectiveness — meaning
the OS API provides no enforcement mechanism.

**Impact.**

Persistent device tracking across RPA rotation: an adversary positioned at
a fixed observation point maintains a continuous track of a specific device's
presence and movement patterns despite the privacy mechanism designed to
prevent this. Long-term behavioral profiling becomes possible. Privacy:
total (device identity is permanently trackable). Confidentiality: none
(payload data was already visible). Integrity: none.

**Detection signature.**

A payload-correlation attack is invisible to the target device: the attacker
only listens. Detection on the defender side requires auditing advertising
payload content across a device's RPA rotations. See operational rule
`BT-PERSISTENT-RANDOM-IN-SL1` — devices with random addresses that persist
in the observation area despite claimed RPA rotation warrant payload-stability
analysis to determine if rotation is effective.

**Real-world reports.**

Becker et al. measured the attack against real consumer devices (smartphones,
fitness trackers, wearables) in controlled studies. Payload rotation was absent
in all tested devices at time of publication (2019). Subsequent OS releases
(iOS 14+ with advertising-payload randomization for some AD types; Android
improvements post-2020) have improved but not eliminated the gap. Many IoT
devices (CGMs, fitness bands, beacons) have not updated payload practices.

**Defenses.**

Rotate advertising payload (including name, manufacturer data, and service
UUIDs) concurrently with RPA rotation. Omit stable device-specific fields
from advertising when a connection-based discovery model is usable. Use
Encrypted Advertising Data (introduced in Core 5.4) for sensitive payload
fields. See §06: `payload-rotation-concurrent-with-rpa`,
`name-omission-policy`, `encrypted-advertising-data`.

---

## Find-My Observer-Side De-anonymization — `findmy-anon-tracking`

**Class.** tracking.

**Severity.** Medium — Apple's Find-My network provides strong privacy against
Apple (Apple cannot link individual reports to individual AirTags without the
owner's private key). However, a passive observer with the owner's public key
can confirm the presence of a specific AirTag in a specific location. Against
a targeted victim whose AirTag is of interest, an observer with the right
key material can track movements without interacting with the Apple network.
This is an architectural limitation of public-key-based crowd-sourced tracking,
not a specific code defect.

**First disclosed.** 2021-06-01 (approximate), Privacy Enhancing Technologies
Symposium (PETs) 2021, by Alexander Heinrich, Milan Stute, Tim Kornhuber, and
Matthias Hollick (TU Darmstadt OpenHaystack project). `[ref:heinrich2021openhaystack]`

**Affected revisions.** Apple Find-My network as reverse-engineered through
early 2021. Apple has made protocol changes since then; the fundamental
architecture remains crowd-sourced LE advertising with rotating public keys.

**Preconditions.**

- The attacker has the owner's advertised public keys (obtained through
  device-owner cooperation, legal process, or prior observation and offline
  key derivation in specific attack variants).
- A passive BLE scan capability to receive the AirTag's rotating advertising
  PDU on channels 37/38/39.
- OR: access to Apple's Find-My query API with valid Apple ID credentials,
  to retrieve encrypted location reports posted by the Apple network.

**Technique.**

Apple's Find-My protocol (reverse-engineered by Heinrich et al.) uses a
rotating elliptic-curve (P-224) key pair per AirTag, with the public key
embedded in the LE advertising payload as Manufacturer Specific Data (AD type
`0xFF`, Apple Company ID 0x004C) in a Find-My-specific format
`[ref:heinrich2021openhaystack]`. The key rotates every 15 minutes (same
interval as the RPA recommendation) and the AdvA in the advertising PDU
rotates with it — so both the address and the payload fingerprint change,
defeating the payload-correlation attack in `rpa-cross-payload-correlation`
above.

However: the advertised public key is the primary identifier. Any party who
possesses the owner's public key sequence (the sequence is derivable from the
master beacon key if the owner's key material is compromised, or from the
device itself during setup) can scan for that key's rotation in advertising
PDUs. More practically: an observer who has obtained even one advertised
public key can track that specific AirTag within Bluetooth range of their
own receiver for the 15-minute rotation window. Chain this across multiple
observers (or use a directional antenna and mobility) to track movements.

For the crowd-sourced Find-My query attack: the observer uploads a query for
location reports associated with a known public key sequence to Apple's
servers. Apple returns encrypted location blobs; only the owner can decrypt
them — but the observer now knows which iPhones were near the target AirTag
at what times (because Apple's server saw those reports). The privacy guarantee
is against Apple, not against an adversary who holds the correct public keys.

**Impact.**

Targeted surveillance of a known device (the AirTag owner's device or a
specific lost item). An adversary tracking a specific individual's AirTag
can determine their location with building-level resolution using crowd-sourced
reports, or with room-level resolution using direct BLE observation. Privacy:
total (against a targeted observer with key material). Confidentiality: none
(no payload decryption occurs). Availability: none.

**Detection signature.**

A passive BLE monitor observing Apple Find-My advertising PDUs
(Manufacturer Specific Data, Company ID 0x004C, byte pattern matching the
Find-My payload format) can identify the presence of AirTags or
Find-My-compatible accessories in the observation area. Tracking a specific
AirTag requires the key material. See operational rule `BT-TRACKER-NAME` —
this rule fires on named tracker identifiers; Find-My anonymized tags will
not have a readable name, but the Manufacturer Specific Data pattern identifies
the protocol class.

**Real-world reports.**

Heinrich et al.'s OpenHaystack project demonstrated the attack and released
tooling for building custom Find-My nodes. Apple has cooperated with the
research community on anti-stalking detection (see `airtag-stalking` below).
The fundamental architecture remains unchanged.

**Defenses.**

No purely defensive countermeasure for a targeted observer with key material.
Physical TSCM (technical surveillance countermeasures) — systematic BLE
scanning of a sensitive area for Find-My advertising PDUs — is the operational
detection posture. Notify AirTag detection policies for iOS/Android users
in a protected space. See §06: `tscm-ble-scanning`, `tracker-detection-policy`.

---

## AirTag Non-Consensual Tracking — `airtag-stalking`

**Class.** tracking.

**Severity.** High — AirTags and similar tracking accessories can be covertly
placed on a target's belongings or vehicle. The tracking infrastructure's
design provides effective stalking capability to a motivated adversary.
Heinrich et al. (2022) demonstrated that platform cross-compatibility for
detection was absent at launch, and that the time-to-detection window was
long enough for real stalking harm. Documented real-world stalking and
burglary facilitation cases make this a confirmed live threat.

**First disclosed.** 2022-06-01 (AirGuard paper), ACM WiSec 2022, by Alexander
Heinrich, Niklas Bittner, and Matthias Hollick. `[ref:heinrich2022airguard]`
AirTags were released by Apple in April 2021; stalking reports emerged
immediately. The AirGuard paper provided the first systematic analysis of
cross-platform detection gaps.

**Affected revisions.** Apple AirTag (first generation, April 2021) and the
Find-My network as deployed through early 2022. Apple and Google have
subsequently made protocol and software changes; cross-vendor detection
improved after the Detecting Unwanted Location Trackers (DULT) specification
was published by the Bluetooth SIG in 2024. However, the tracking capability
itself is inherent to crowd-sourced BLE location infrastructure.

**Preconditions.**

- The attacker obtains physical access to the target's vehicle, bag, luggage,
  or clothing — sufficient to place an AirTag (38 mm coin-sized device).
- The target carries a smartphone (iPhone or Android) without an active
  AirTag detection application, or is detected by iOS anti-stalking alerting
  but takes no action.
- The Apple Find-My network is active in the target's area (effectively
  anywhere with iPhone population density).

**Technique.**

An AirTag placed on a target's belongings continuously advertises BLE PDUs
on the Find-My protocol format (see `findmy-anon-tracking` above). Nearby
iPhones (the crowd-sourced network) upload encrypted location reports to
Apple. The attacker queries Apple's Find-My service with the AirTag's
owner credentials and receives location updates, typically within hours of
the target moving through any area with iPhone users.

Heinrich et al. (2022) conducted a real-world field study, placing AirTags
with consent on volunteer subjects and measuring detection time and detection
reliability across platforms `[ref:heinrich2022airguard]`. Key findings:
iOS detected an unknown AirTag following a user after 8–24 hours (now faster
with subsequent updates), but only if the user had iOS 14.5+; Android users
received no native detection at time of the paper. The AirGuard application
they released provided Android-side detection by continuously scanning for
Find-My advertising PDUs and alerting if the same payload was observed
following the user across location changes.

The DULT (Detecting Unwanted Location Trackers) specification adopted by the
Bluetooth SIG in 2024 establishes cross-platform detection standards. Apple
and Google co-authored it; it defines a common BLE advertising pattern for
compliant trackers to emit when separated from their owner, enabling any
DULT-aware application to alert the user.

**Impact.**

Physical safety risk to stalking victims. Property crime (vehicle tracking for
burglary timing or relay-attack preposition). Corporate espionage (tracking
executive movements). Privacy: total (location history continuously available
to the attacker). Confidentiality: none. Integrity: none. Availability: none.

**Detection signature.**

A BLE monitor scanning for sustained presence of the same Find-My advertising
payload across multiple scan cycles — especially in a protected facility or
vehicle — indicates a potentially planted tracker. The operational rule
`BT-TRACKER-NAME` fires on known tracker advertising-name patterns; see also
`BT-PERSISTENT-RANDOM-IN-SL1` for an RPA-carrying device with unusual
persistence. The `findmy-anon-tracking` payload pattern (Manufacturer Specific
Data, Apple Company ID 0x004C, Find-My format byte) is the definitive
detection signal for AirTags without a readable name.

**Real-world reports.**

Numerous domestic violence, stalking, and burglary cases involving AirTags
were reported beginning April 2021. Court records in the United States
documented at least several dozen criminal cases involving AirTag stalking
by 2023. Law enforcement agencies in multiple countries issued public
advisories about AirTag misuse. Apple settled a class-action lawsuit in 2023
related to AirTag stalking and committed to anti-stalking improvements
including faster detection intervals.

**Defenses.**

Operate AirTag / tracker detection scans in sensitive facilities (see
`tscm-ble-scanning`). Enforce a BLE monitoring policy that flags persistent
Find-My advertising PDUs in protected spaces. Install cross-platform
unwanted-tracker detection (AirGuard for Android; native on iOS 17+). See
§06: `tscm-ble-scanning`, `tracker-detection-policy`, `dult-compliance`.

---

## BLUFFS — BR/EDR Session Forward and Future Secrecy Failure — `bluffs`

**Class.** key-recovery; downgrade.

**Severity.** High — BLUFFS (Bluetooth Forward and Future Secrecy attacks) is
a family of six attacks (three novel, three building on prior work) against
the BR/EDR session key derivation mechanism in Secure Connections mode.
A successful BLUFFS attack breaks forward secrecy (past sessions can be
decrypted once the session key is recovered) and future secrecy (the attacker
can maintain a decryption capability across reconnections). BLUFFS closes the
loop on the KNOB–BIAS–BLUFFS trilogy of BR/EDR session-layer attacks.

**First disclosed.** 2023-11-26, ACM CCS 2023, by Daniele Antonioli.
`[ref:antonioli2023bluffs]`

**Affected revisions.** Bluetooth Core 4.2 through 5.4 (Secure Connections
mode). CVE-2023-24023. The attack exploits the session key derivation function
(`KDF`) in Secure Connections, specifically that the same long-term key (link
key) combined with predictable RAND values can be forced to yield the same or
correlated session keys across connections.

**Preconditions.**

- The attacker must be positioned as a man-in-the-middle on the BR/EDR link,
  or at minimum must be able to observe and inject LMP PDUs (the same
  capability required for KNOB).
- Both victim devices must use Secure Connections mode (Core 4.2+); Legacy
  mode is not vulnerable to this specific mechanism but is vulnerable to
  KNOB and BIAS.
- The attacker does not need to know the long-term link key.

**Technique.**

BR/EDR Secure Connections derives a session key using a KDF that takes the
link key (LK), a nonce from each side (`LMP_au_rand`), and the RAND values.
Antonioli identified that an attacker who can control or predict the RAND
values from both sides — by injecting or replaying `LMP_au_rand` PDUs — can
force the session-key derivation to produce either a known key (in the
strongest attack variant) or a correlated key (in weaker variants)
`[ref:antonioli2023bluffs]`.

Six attacks are presented:

1. **Forced-same-session-key**: attacker replays old RAND values to force
   both sides to derive the same session key as a prior session — breaking
   forward secrecy for captured prior traffic.
2. **Forced-known-session-key**: attacker injects RAND = 0 (or another
   attacker-chosen value) into both sides, derives a known session key,
   and decrypts in real time.
3–6: Weaker variants combining partial RAND control with key-size reduction
(KNOB-style entropy reduction) and role manipulation (BIAS-style).

The LMP PDUs involved are `LMP_au_rand`, `LMP_sres`, and the session-key
derivation sequence (Core Vol 2 Part H §4). These are in the controller,
below HCI, and not visible to host software — the same fundamental
architectural property that makes KNOB and BIAS undetectable at the host.

**Impact.**

Breaking forward secrecy: an attacker who recorded past BR/EDR sessions can
decrypt them retrospectively once the session key is compromised in any of
the six attack variants. Breaking future secrecy: an attacker who maintains
MiTM position can decrypt all future sessions without needing to re-attack
each one. Confidentiality: total (for sessions within the attack scope).
Integrity: none (BLUFFS is a key-recovery/downgrade; injection requires BIAS
or separate capability). Availability: none.

**Detection signature.**

Same detection surface as KNOB: LMP-layer injection is not visible to
standard Bluetooth scanning infrastructure. Host-side indicators — unexpected
disconnection, authentication errors — may appear if injection fails. A
BR/EDR protocol analyzer with LMP decode capability can look for repeated
or zero-value `LMP_au_rand` PDUs, which are detectable anomalies. See
the `knob` detection signature for closely related tooling discussion.

**Real-world reports.**

CVE-2023-24023 was assigned; coordinated disclosure was completed with major
Bluetooth stack vendors before CCS 2023. Apple, Google, and Microsoft issued
advisories. At the time of writing (2026-05), patches had been deployed in
all major platforms. No confirmed in-the-wild exploitation.

**Defenses.**

Apply firmware and OS patches that enforce RAND uniqueness per session (the
SIG errata prevents session-key reuse). Transition to LE Secure Connections
for data-bearing profiles. The KNOB minimum-key-entropy requirement (post-2019
SIG errata) partially limits BLUFFS variant 5–6; the BIAS mutual-authentication
requirement (post-2020 SIG errata) does not directly block BLUFFS but reduces
the attacker's maneuvering room. See §06: `apply-bt-security-patches`,
`prefer-lesc-pairing`, `enforce-min-key-entropy`.

---

## BTLEJack — BLE Connection Sniffing and Hijacking — `btlejack`

**Class.** eavesdrop; spoof.

**Severity.** Medium — BTLEJack enables a low-cost adversary (Nordic
nRF51/nRF52 hardware, approximately USD 20) to sniff established BLE
connections by predicting hop sequences and to inject or hijack those
connections in some configurations. The attack requires observing the
`CONNECT_IND` or using active connection-following techniques. Severity
is medium rather than high because (a) modern CSA#2 connections are harder
to predict, (b) link-layer encryption prevents payload recovery without
the session key, and (c) the tooling is practical only against unencrypted
or weakly configured targets.

**First disclosed.** 2018-08-10 (DEF CON 26 / Hardwear.io 2018), by Damien
Cauquil (Virtualabs). `[ref:cauquil2018btlejack]`

**Affected revisions.** All BLE connections using Channel Selection Algorithm
#1 (pre-Core 5.0 or CSA#1 fallback). CSA#2 (Core 5.0+) is harder but
not fully immune.

**Preconditions.**

- For sniffing from `CONNECT_IND`: passive observation of the advertising
  channel at the moment of connection establishment to capture `CONNECT_IND`
  parameters (AA, CRCInit, ChM, Hop, SCA, timing).
- For active connection-following without `CONNECT_IND`: repeated scanning
  on data channels to detect the Access Address and reconstruct connection
  parameters — more difficult but demonstrated by BTLEJack.
- Low-cost Nordic Semiconductor development board with BTLEJack firmware.
- For hijacking: ability to transmit after connection sniffing.

**Technique.**

BTLEJack (building conceptually on prior work by Mike Ryan's BTLE sniffer)
provides a practical, low-cost implementation of BLE connection sniffing
and hijacking using modified Nordic nRF51/nRF52 firmware `[ref:cauquil2018btlejack]`. The tool operates in three modes:

1. **Sniff** — captures `CONNECT_IND` on the advertising channel, extracts
   connection parameters, and follows the connection hop sequence by tuning
   to the computed next data channel ahead of each connection event. On
   unencrypted connections, full L2CAP / GATT / ATT payload is captured.
   This is essentially a commodity implementation of InjectaBLE's passive
   phase.
2. **Jam** — transmits a jamming signal on the computed next data channel
   to cause the `CONNECT_IND` connection to fail, denying service.
3. **Hijack** — after jamming the legitimate Central's transmission in a
   connection event, injects a PDU posing as the Central to the Peripheral.
   If the Peripheral accepts, BTLEJack has hijacked the connection and can
   impersonate the Central.

The connection-following relies on the same `CONNECT_IND` disclosed
parameters as InjectaBLE (`le-access-address` and connection parameters from
§03; the `CONNECT_IND` PDU from §02). BTLEJack's practical novelty is the
accessibility: a USD 20 board, open-source firmware, and a Python API make
the attack accessible to assessors and adversaries alike, far below the
threshold of the SDR platforms used in earlier research.

**Impact.**

For sniffing unencrypted connections: full payload recovery (GATT values,
AT commands, HID keystrokes). For jamming: denial of service to the BLE
connection. For hijacking: impersonation of the Central to the Peripheral.
Confidentiality: total for unencrypted sniffed connections. Integrity:
partial for jamming. Privacy: partial (connection parameters and session
pattern exposed).

**Detection signature.**

BTLEJack's sniffing mode is entirely passive and undetectable by the target
devices. Jamming causes connection timeouts visible as supervision timeout
events at the host level. Hijacking may cause authentication or sequence-
number mismatches visible to the legitimate Central after the hijacker
takes over. See operational rule `BT-PERSISTENT-RANDOM-IN-SL1` for rogue
LE emitters; a BTLEJack hijacking device would appear on the data channel
(not advertising channels) and would not be caught by advertising-channel
scanning alone.

**Real-world reports.**

BTLEJack is used in authorized BLE security assessments. No documented
criminal in-the-wild use. The tool is widely known in the BLE security
community and was the practical precursor to InjectaBLE's more systematic
academic treatment.

**Defenses.**

Enable LE link encryption for all data-bearing BLE connections. This does not
prevent sniffing of connection metadata or denial-of-service via jamming, but
it prevents payload recovery. Disable connection features that require
unencrypted operation. See §06: `enforce-ble-link-encryption`,
`monitor-ll-control-anomalies`.

---

## E0 Stream Cipher — Deprecated BR/EDR Encryption — `e0-cipher-deprecated`

**Class.** key-recovery.

**Severity.** Low — the E0 stream cipher used in BR/EDR (Core Vol 2 Part H §8)
has known cryptographic weaknesses, but practical exploitation requires
prohibitive computational resources for real-world key lengths (7–16 bytes).
With the SIG's post-KNOB minimum of 7 bytes (56-bit entropy), offline attack
is computationally expensive. More importantly, E0 is forbidden in Core 5.0+
when Secure Connections mode is used; the attack is largely of historical
interest for devices that downgrade to Legacy BR/EDR encryption.

**First disclosed.** Theoretical weakness of E0 was identified in the early
2000s; Fluhrer and Lucks (2001), and separately Lu et al. (2004), published
attacks on E0 with full-key complexity improvements. No BibTeX entry is added
to this monograph for these papers as they pre-date the engagement period and
are cited here for historical completeness only. `[ref:bt-core-5-4]`

**Affected revisions.** Core 1.0B through Core 4.2 (Legacy BR/EDR encryption).
Core 5.0+ forbids E0 when Secure Connections mode is negotiated; E0 remains
in the specification for backward compatibility.

**Preconditions.**

- The attacker must capture a sufficient volume of ciphertext from the target
  BR/EDR connection (impractical to collect without following the hop
  sequence, which requires knowing the piconet parameters).
- The target devices must be using legacy E0 encryption (both devices negotiate
  down to legacy, or either device is a pre-Core-5.0 device).
- The key entropy must be forced low (e.g., via KNOB) for practical attack;
  theoretical 128-bit E0 is not practically attacked.

**Technique.**

E0 is a stream cipher combining three LFSRs and a combiner function
`[ref:bt-core-5-4]` (Core Vol 2 Part H §8). Published attacks reduce the
effective security below the key length's theoretical maximum, particularly
when the IV (clock-derived) is known. In combination with KNOB's key-size
reduction to 1 byte, E0 with 8-bit entropy is attacked by exhaustive key
search in under a second. Without KNOB, E0 with 7-byte entropy requires
approximately 2^56 operations — infeasible in real time for casual adversaries
but within reach of nation-state-level computing resources.

**Impact.**

Historical / theoretical. In combination with KNOB: session decryption is
trivially fast. Without KNOB: computationally expensive but not theoretically
impossible for powerful adversaries. Confidentiality: partial (with KNOB) to
none (standalone, practical).

**Detection signature.**

Devices advertising BR/EDR Secure Connections support in the `EIR` flags
(Extended Inquiry Response, FHS packet bit) but negotiating down to Legacy
encryption may indicate downgrade. Host-level logging of negotiated encryption
type can identify Legacy E0 usage. See `BT-PERSISTENT-NAMED-IN-SL1` for
persistent BR/EDR emitter baseline.

**Real-world reports.**

No confirmed real-world mass-exploitation of E0 outside of laboratory
conditions. The KNOB combination raises the practical risk; post-KNOB patching
and the Secure Connections mandate in Core 5.0+ have largely retired E0 in
modern deployments.

**Defenses.**

Mandate Secure Connections mode where supported (BR/EDR SC uses AES-CCM, not
E0). Apply the post-KNOB minimum key entropy. Prefer LE Secure Connections
for all new device designs. See §06: `enforce-secure-connections-mode`,
`enforce-min-key-entropy`.

---

## BlueSnarf / BlueJack OBEX Abuse — `bluesnarf-bluejack-historical`

**Class.** eavesdrop.

**Severity.** Low — BlueSnarf (2003) and BlueJacking (2003) were early attacks
exploiting OBEX (Object Push / FTP profiles) and discoverable mode. BlueSnarf
allowed unauthorized access to the phonebook and calendar of a discoverable
device without authentication in certain Nokia, Sony Ericsson, and Ericsson
devices. BlueJacking sent unsolicited business cards or messages as an OBEX
push. Neither attack is practically relevant against modern devices; OBEX
implementations now require authentication pairing, and general discoverability
has been restricted on modern platforms. Included for historical catalog
completeness. `[ref:bt-core-5-4]`

**First disclosed.** BlueSnarf: 2003-11 (Al Digital, Martin Herfurt and Adam
Laurie). BlueJacking: 2003 (informal community origin). No primary academic
paper is cited for this entry — the original 2003 advisories pre-date this
monograph's citation scope.

**Affected revisions.** Core 1.0B through 1.2 implementations with OBEX FTP
enabled without authentication. Fixed in most implementations by 2004–2005
through authentication enforcement. Core 5.4 does not define unauthenticated
OBEX access.

**Preconditions.**

- Target device in general discoverable mode.
- Target device running OBEX Object Push or FTP service without
  authentication (device-specific; limited to vulnerable firmware from
  Nokia 6310, 7650, 8910; Sony Ericsson T610; Ericsson T68i and others).
- Attacker within BR/EDR radio range.

**Technique.**

BlueSnarf exploited a failure to authenticate OBEX FTP connections
(PSM 0x0003 via RFCOMM) on certain early 2G phone firmware, allowing a
connecting device to browse and download contacts, calendars, and messages
without pairing. BlueJacking sent OBEX push PDUs as vCard objects using the
device's name field as the message payload — not a data theft but an
annoyance / social engineering vector. Both relied on the `discoverable-mode-control` gap (§04) and the OBEX-over-RFCOMM protocol path described in §01.

**Impact.**

Confidentiality: partial (BlueSnarf — contacts/calendar data from specific
vulnerable devices, 2003-vintage). Integrity: none. Availability: none.
Privacy: partial.

**Detection signature.**

Not practically relevant to monitor for in modern environments. An anomalous
OBEX FTP connection to a device without a prior authenticated pairing is the
historical signal.

**Real-world reports.**

Widely reported in 2003–2004 technology press; several competitions ("bluesnarf
challenges") at security conferences demonstrated the attack live. No
significant documented harm beyond data theft from vulnerable early phones.
Entirely mitigated in modern Bluetooth stacks.

**Defenses.**

No action required for modern devices — authentication enforcement in OBEX
profiles eliminates this vulnerability. Historical note: this attack motivated
the SIG's post-1.2 authentication requirements and the restriction of general
discoverability in modern platform defaults. See §06:
`restrict-obex-unauthenticated-access` (historical; implemented).

---

## TODO items

- TODO: Add a BLE Mesh-specific attack entry (provisioning replay, relay
  privacy attacks, mesh key-refresh failure) once a citable primary source
  (peer-reviewed or refereed conference paper) is identified. The Bluetooth
  SIG's Mesh Profile 1.1 errata for provisioning confidentiality are a
  starting point but do not alone constitute a primary source. Skip for now
  per authoring instructions.

- TODO: Cross-reference §02's `LL_ENC_REQ` / `LL_ENC_RSP` byte-layout
  TODO (noted in §02 TODO block) — the KNOB description above is the
  consumer of those fields and should be updated when §02's LL encryption
  PDU diagrams are finalized.

- TODO: Verify that the BLUFFS CVE-2023-24023 patch status for major
  Linux distributions (Debian Bookworm, Ubuntu 22.04 LTS, Ubuntu 24.04)
  is accurate as of 2026-05. Current statement reflects 2023 CCS
  coordinated-disclosure reports; a post-2025 patch survey may revise
  this.

- TODO: The `rpa-cross-payload-correlation` section cites §04's
  `payload-rotation-discipline` control. §04 does not contain an entry
  with that exact control ID (the table uses `payload-rotation-discipline`
  as a conceptual label, but the canonical ID in the §04 index is
  `payload-rotation-discipline` — this should be verified against
  `04_emission_controls.md` and `identifiers.yaml` for exact alignment).
  Non-blocking for this section; flag for §04 author review.

- TODO: §03 / §04 inconsistency observed — §04 lists `non-discoverable-mode`
  as a control in the index, but §03 (identifiers) does not have a
  corresponding identifier for "discoverability state." The `bd-addr`
  identifier entry references `discoverable-mode-control` as the relevant
  mitigation; however, as noted in the §04 README status note, there is a
  potential redundancy between `discoverable-mode-control` and
  `non-discoverable-mode` that was flagged in §04's authoring. This §05
  uses `discoverable-mode-control` consistently; do not edit §03 or §04.
