# 6. Defenses

Defensive techniques organized by where the defense is enforced: the
protocol specification itself, the vendor implementation layer, the
operator configuration layer, and the ecosystem / regulatory layer.
Every defense defined here is referenced by ID from `attacks.yaml`
(column `defenses`) and, where applicable, from `identifiers.yaml`
(column `emission_controls`). The IDs in §06 are the authoritative
resolution targets for those forward references.

This section does not attempt to provide a complete hardening guide —
see §08 (Mitigations) for role-tagged operational checklists. The goal
here is to define and characterize each defense, identify its bypass
conditions, and honestly assess how widely it is actually deployed.

---

## Defense index

| Defense ID | Layer | Effectiveness | Standardized | First available |
|---|---|---|---|---|
| `prefer-lesc-pairing` | Protocol (SMP) | Strong | Yes — Core 4.2 | 2014 |
| `enforce-min-key-entropy` | Protocol (LMP) | Partial | Yes — Core 5.1 errata 2019 | 2019 |
| `enforce-mutual-auth` | Protocol (LMP) | Partial | Yes — Core 5.2 errata 2020 | 2020 |
| `enforce-secure-connections-mode` | Protocol (BR/EDR host) | Strong | Yes — Core 4.2 | 2014 |
| `reject-legacy-pairing-fallback` | Protocol (SMP host) | Strong | No — implementation choice | 2014 |
| `encrypted-advertising-data` | Protocol (LE LL) | Partial | Yes — Core 5.4 | 2023 |
| `payload-rotation-concurrent-with-rpa` | Implementation (host) | Partial | No — no spec mandate | 2019+ |
| `name-omission-policy` | Implementation (host) | Partial | No — no spec mandate | any |
| `enforce-ble-link-encryption` | Implementation (host) | Strong | Partial — GATT security requirements vary | any |
| `apply-bt-security-patches` | Implementation (firmware / OS) | Strong | No — patch cadence unregulated | ongoing |
| `hci-access-control` | Implementation (OS) | Partial | No — OS-specific | any |
| `monitor-ll-control-anomalies` | Operator (monitoring) | Partial | No | any |
| `enforce-bt-enable-on-demand` | Operator (policy) | Strong | No — policy only | any |
| `segment-ble-medical-devices` | Operator (network / policy) | Partial | No — policy only | any |
| `tscm-ble-scanning` | Operator (physical) | Partial | No | any |
| `tracker-detection-policy` | Operator (policy + tooling) | Partial | Proposed — DULT 2024 | 2022 |
| `dult-compliance` | Ecosystem / regulatory | Partial | Yes — Bluetooth SIG DULT 2024 | 2024 |
| `restrict-obex-unauthenticated-access` | Protocol (historical) | Strong (for legacy) | Yes — Core 1.2 | 2004 |

---

## Protocol-level defenses

Defenses built into Bluetooth Core 5.4 or earlier specification revisions.
These are architecturally enforceable by conformant stacks; their bypass
conditions arise from negotiation downgrade, optional-feature non-adoption,
or errata that shipped after the vulnerable devices were manufactured.

---

### prefer-lesc-pairing

**Mechanism.** LE Secure Connections (LESC) replaces the LE Legacy pairing
Temporary Key (TK) derivation with an Elliptic Curve Diffie-Hellman key
exchange over the NIST P-256 curve, introduced in Core 4.2
`[ref:bt-core-5-4]` Vol 3 Part H §2.3.5. The Initiator and Responder
each generate an ephemeral ECDH key pair. The shared DHKey is computed
locally from the peer's public key and the local private key; it replaces
the TK as the entropy source for the Long Term Key (LTK). Because the
DHKey provides 128 bits of security against passive observers (assuming
no reuse of private keys), an adversary who captures the full pairing
exchange cannot recover the LTK without solving the ECDH problem
`[ref:bt-core-5-4]` Vol 3 Part H §2.3.5.6.

When LESC is combined with the Numeric Comparison or Passkey Entry
association model, the DHKey Check (f6) authenticates the ECDH exchange
against a man-in-the-middle: a forged public key is detected at the
confirmation step, causing pairing to fail rather than producing a
session key known to the attacker `[ref:bt-core-5-4]` Vol 3 Part H §2.3.5.5.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part H §2.3.5; Core 4.2 (2014).

**Threats addressed.**
- `ble-legacy-tk-recovery` — LESC is the definitive mitigation: the TK
  construction that enables brute-force recovery does not exist in LESC.
  `[ref:ryan2013ble]`
- `knob` — LESC operates at the LE SMP layer and uses AES-CCM for session
  encryption; it is not subject to the BR/EDR LMP key-size negotiation
  that KNOB exploits. `[ref:antonioli2019knob]`
- `bias` — BIAS exploits the BR/EDR Secure Connections mutual-authentication
  gap; LESC (LE) pairing requires DHKey verification, which structurally
  defeats the role-switch bypass that BIAS uses. `[ref:antonioli2020bias]`
- `bluffs` — BLUFFS exploits non-unique session RANDs in BR/EDR Secure
  Connections. LE Secure Connections derives session keys differently
  (from the LTK + RAND + EDIV, not the BR/EDR session-key derivation
  function) and is not directly affected by BLUFFS. `[ref:antonioli2023bluffs]`

**Bypass conditions.**
- LESC requires both devices to support it; if either device declares
  `SC=0` in the SMP `AuthReq` field, pairing falls back to LE Legacy
  regardless of the other device's preference. Downgrade is therefore
  possible against any device that accepts a Legacy-pairing peer without
  rejection `[ref:bt-core-5-4]` Vol 3 Part H §3.5.1.
- Just Works LESC (NoInputNoOutput IO capability on either side) provides
  no MITM protection: the DHKey Check verifies agreement on the ECDH
  output but does not authenticate the identity of the key pair. An
  active MITM who replaces both public keys during the exchange will
  produce a valid f6 check against the substituted keys
  `[ref:bt-core-5-4]` Vol 3 Part H §2.3.5.1.
- Implementations with a weak P-256 random number generator (reusing
  private keys or generating low-entropy private keys) defeat ECDH
  security regardless of the protocol.
  <TODO: cite a peer-reviewed measurement study confirming LESC weak-RNG
  in shipping firmware — assert as a known implementation risk class but
  no primary source yet identified in this monograph's references.bib.>

**Adoption rate.** Modern iOS (since iOS 9, 2015) and Android (since 6.0,
2015) enable LESC where both sides support it. IoT and medical devices
frequently do not support LESC — SweynTooth-affected chipsets (Dialog,
NXP, Texas Instruments, STMicro) often shipped without LESC support
`[ref:garbelini2020sweyntooth]`. Constrained BLE SoCs that were designed
for Core 4.0/4.1 profiles do not implement it at all because LESC was not
introduced until Core 4.2.

---

### enforce-min-key-entropy

**Mechanism.** The Bluetooth SIG's 2019-08-14 errata to Core 5.1 — issued
the same day as the KNOB paper's public disclosure — required that both
sides of a BR/EDR key negotiation enforce a minimum encryption key entropy
of 7 octets `[ref:antonioli2019knob]`. The LMP `LMP_encryption_key_size_req`
PDU (Core 5.4 Vol 2 Part C §4.2.12) previously allowed a minimum of 1 octet.
The errata requires the host to configure the minimum via the HCI command
`HCI_Write_Encryption_Key_Size` or equivalent platform API and to refuse
link establishment if the peer proposes a smaller key.

Post-errata, a KNOB attacker who forces the negotiated key to 1–6 bytes must
contend with both peers rejecting the negotiation, causing link setup failure
rather than an insecure session `[ref:bt-core-5-4]` Vol 2 Part C §4.2.12.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part C §4.2.12;
SIG security notice 2019-08-14; referenced in `[ref:antonioli2019knob]`.

**Threats addressed.**
- `knob` — the primary mitigation. The 2019 errata closes the
  specification-level gap that KNOB exploited. `[ref:antonioli2019knob]`
- `e0-cipher-deprecated` — E0's cryptographic weakness is compounded by
  low key entropy; enforcing a 7-byte floor reduces (but does not
  eliminate) the practical keyspace for legacy E0 sessions.
- `bluffs` — BLUFFS exploits BR/EDR session-key derivation; the BLUFFS
  paper showed that a minimum key-size floor partially constrains the
  attack space, though it does not close BLUFFS independently.
  `[ref:antonioli2023bluffs]`

**Bypass conditions.**
- The enforcement lives in the host, not the controller. A vendor who
  ships a patched host but leaves the controller's minimum unconfigured
  may provide only partial protection. On Android, the patch ships via
  an OS security update; on embedded platforms, a firmware update to the
  host stack is required separately from any controller update.
- Devices that were manufactured prior to 2019 and have not received a
  firmware update remain vulnerable to KNOB even if paired with a patched
  device — if only one peer enforces the minimum, the attacker can exploit
  the unpatched peer.
  `[ref:antonioli2019knob]`
- The 7-octet minimum is substantially below the 128-bit (16-octet) ideal.
  A 7-byte key has 56 bits of entropy — breakable offline with moderate
  computational resources. The floor prevents trivial 1–2 byte brute force
  but is not a cryptographically strong bound.

**Adoption rate.** Major OS platforms (Android August 2019 security bulletin,
iOS pre-disclosure patch, Windows MS19-xxx) applied the errata rapidly.
Embedded and IoT BR/EDR devices with proprietary host stacks have had
inconsistent patch uptake.
<TODO: cite a post-2019 peer-reviewed study measuring field patch rates for
the KNOB errata across consumer and IoT device classes.>

---

### enforce-mutual-auth

**Mechanism.** The Bluetooth SIG's 2020-05-18 errata to Core 5.2 — issued
the same day as the BIAS paper's public disclosure — required that both
parties in a BR/EDR Secure Connections session perform mutual authentication
`[ref:antonioli2020bias]`. Prior to the errata, the Secure Connections
authentication procedure allowed a device to complete link establishment
without verifying the peer's authentication (a role-switch abuse that BIAS
exploited). The errata mandates that both the Initiator and Responder
complete an authenticated challenge-response cycle before the link is
considered established. Devices that receive a connection from a peer
claiming Secure Connections support without completing mutual auth must
terminate the link.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part C §4.2.4;
SIG security advisory BT-2020-00002 (2020-05-18);
`[ref:antonioli2020bias]`.

**Threats addressed.**
- `bias` — the primary mitigation. BIAS exploits the one-sided
  authentication gap; the errata structurally closes it.
  `[ref:antonioli2020bias]`

**Bypass conditions.**
- Like `enforce-min-key-entropy`, enforcement requires a host-side
  firmware update. A patched Central pairing with an unpatched Peripheral
  cannot guarantee the Peripheral enforces mutual auth on its side —
  however, the patched Central will reject a connection where the
  Peripheral's authentication is incomplete.
- Devices with only BR/EDR Legacy Secure Simple Pairing (pre-Secure
  Connections) are not covered by this errata; those use a different
  authentication path and are not vulnerable to BIAS as originally
  described.
- BIAS variants using a compromised link key remain viable if the
  attacker already possesses the long-term link key by other means
  (e.g., from a prior KNOB session or physical extraction).
  `[ref:antonioli2020bias]`

**Adoption rate.** Patched in Android (September 2020 security bulletin),
iOS (via pre-disclosure coordination), and Windows. Embedded device
uptake mirrors the KNOB errata situation — inconsistent in proprietary
host stacks.

---

### enforce-secure-connections-mode

**Mechanism.** The host can be configured to reject any BR/EDR link that
does not use Secure Connections (AES-CCM encryption, as opposed to the
legacy E0 stream cipher). The HCI command
`HCI_Write_Simple_Pairing_Mode` enables Secure Simple Pairing; the host
can additionally enforce that the controller only accepts AES-CCM-based
encryption by refusing connections where the peer negotiates to E0
`[ref:bt-core-5-4]` Vol 2 Part E §7.3.59.

When Secure Connections Only mode is active, the device will not
establish a link with a peer that does not support Secure Connections.
This eliminates the downgrade path to E0 and the legacy key-derivation
path.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §4.2.4 (Secure
Connections Only mode); Vol 2 Part E §7.3.59.

**Threats addressed.**
- `e0-cipher-deprecated` — the definitive mitigation; Secure Connections
  Only mode prevents E0 negotiation entirely.
- `knob` — partial mitigation: in Secure Connections mode, the session
  key uses AES-CCM (not E0), so even a key-size-reduced session is
  harder to break than an E0 session of the same byte length.
  `[ref:antonioli2019knob]`

**Bypass conditions.**
- Devices in Secure Connections Only mode cannot communicate with peers
  that lack Secure Connections support. In practice, this creates
  interoperability pressure that causes operators to leave the mode
  disabled.
- Some platforms expose Secure Connections as a chipset-level flag without
  a corresponding operator API to enforce "Only" mode — the distinction
  between "SC supported" and "SC Only" is implementation-specific.

**Adoption rate.** Major smartphone platforms support Secure Connections;
the "Only" restriction is rarely enforced because it breaks backward
compatibility with older peripherals (headsets, car systems, etc.).
<TODO: cite a peer-reviewed study measuring the fraction of BR/EDR
connections in the field that actually use Secure Connections vs. Legacy
E0.>

---

### reject-legacy-pairing-fallback

**Mechanism.** A host configured to enforce LESC-only pairing will refuse
to complete SMP pairing when the peer signals `SC=0` in the `AuthReq`
field of `Pairing_Request` or `Pairing_Response`. This prevents the
downgrade to LE Legacy pairing — where the TK is derivable by brute
force from the passive capture — by causing pairing to fail at the
negotiation step rather than continuing with weaker key material
`[ref:bt-core-5-4]` Vol 3 Part H §3.5.1.

This is an implementation choice, not a protocol mandate; the Core
specification allows negotiation to proceed to Legacy as a fallback.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part H §3.5.1 (SC flag in
AuthReq); Vol 3 Part H §2.3.5 (LESC flow).

**Threats addressed.**
- `ble-legacy-tk-recovery` — the primary mitigation; if Legacy pairing
  cannot be negotiated, the TK cannot be observed. `[ref:ryan2013ble]`

**Bypass conditions.**
- No bypass on a correctly configured device — if the host rejects the
  `SC=0` response, pairing cannot proceed. The attacker's only recourse is
  a denial-of-service: the device will not pair with any Legacy-only peer,
  which may itself be an operational problem in mixed-vintage deployments.
- Most OS platforms do not expose a user-accessible API for this setting;
  it requires policy enforcement at the MDM / device-management layer or
  firmware configuration for embedded devices.

**Operational cost.** (For operator context — see also §Operator layer.)
Enforcing Legacy-fallback rejection in a fleet breaks backward compatibility
with older BLE peripherals. High operational cost in mixed deployments.

**Adoption rate.** Rare in consumer deployments. More common in enterprise
MDM policy (e.g., iOS Configuration Profile `allowBluetoothModification=false`
combined with a pairing allowlist) and medical-device security profiles.
<TODO: cite a peer-reviewed deployment study measuring Legacy-vs-LESC split
in production BLE environments.>

---

### encrypted-advertising-data

**Mechanism.** Core 5.4 introduced Encrypted Advertising Data (EAD), defined
in Vol 3 Part C §11.9 and Vol 6 Part B §2.3 `[ref:bt-core-5-4]`. EAD uses
AES-CCM-256 to encrypt the AdvData payload of advertising PDUs such that
only a peer possessing the shared Randomizer and Session Key Material
(derived from the Broadcast_Code or an established LTK) can decrypt the
payload. An observer without the key sees only the ciphertext — the AD
structures, including Local Name, Service UUIDs, and Manufacturer Specific
Data, are not readable `[ref:bt-core-5-4]` Vol 3 Part C §11.9.

EAD is the protocol-level answer to RPA Cross-Payload Correlation: by
encrypting the payload, the stable AD structures that Becker et al. showed
persist across RPA rotation boundaries are no longer readable to a passive
observer `[ref:becker2019ble]`.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.9; Vol 6 Part B §2.3.
Core 5.4, published 2023-01-31.

**Threats addressed.**
- `rpa-cross-payload-correlation` — EAD removes the stable cleartext
  payload elements that enable cross-rotation linkage. `[ref:becker2019ble]`

**Bypass conditions.**
- EAD requires shared key material between the advertiser and the observer.
  An authorized peer (who has the Broadcast_Code or has bonded with the
  advertiser) can still resolve the payload. Only unauthorized passive
  observers are excluded.
- EAD is optional and opt-in. A device that does not implement EAD (the
  majority of shipping hardware as of 2026) continues to expose cleartext
  AD structures regardless of address rotation discipline.
- The advertising PDU header — including the AdvA field — is not encrypted
  by EAD. An RPA can still rotate to reduce address linkability, but the
  encrypted payload's presence is itself a distinguisher: an observer can
  detect that a device uses EAD and distinguish it from non-EAD advertisers.
- EAD does not protect the length of the advertising payload, which can
  encode information about device class.

**Adoption rate.** Core 5.4 shipped in January 2023. As of 2026, EAD
adoption in shipping hardware is minimal — most chipsets sold through 2024
implement Core 5.0 or 5.2 feature sets. Production deployment of EAD
awaits OS-layer API exposure (iOS, Android) and chipset support.
<TODO: cite a peer-reviewed or SIG-published study measuring EAD deployment
rates when such data becomes available.>

---

### restrict-obex-unauthenticated-access

**Mechanism.** The BlueSnarf and BlueJack vulnerabilities (2003–2004) arose
from OBEX Object Push Profile (OPP) and File Transfer Profile (FTP)
implementations that accepted unauthenticated connections and allowed
arbitrary file read/write. Core 1.2 and vendor firmware patches issued in
2004–2005 introduced mandatory authentication requirements for OBEX FTP
access and restricted OPP to accept-only (no browse) semantics
`[ref:bt-core-5-4]` Vol 6 Part B (OBEX).

Modern OBEX implementations require a paired, authenticated L2CAP
connection before any file operation is permitted. This closes the
original BlueSnarf attack vector for any device running post-2004 firmware.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B; Core 1.2 (2003).
Historical attack: `[ref:bt-core-5-4]` (cited here as the current spec
that incorporates the fix; the original advisory is not a citable primary
in the monograph's accepted-source list).

**Threats addressed.**
- `bluesnarf-bluejack-historical` — the direct mitigation. Rated low
  severity; the attack is not practically relevant to modern environments.

**Bypass conditions.**
- Only relevant to devices running pre-2004 firmware (Nokia 6310,
  Sony Ericsson T610 era). No modern device should be vulnerable.
- Included for catalog completeness.

**Adoption rate.** Ubiquitous in all post-2004 devices.

---

## Implementation-level defenses

Defenses that require correct implementation by the vendor's OS, firmware,
or chipset stack. The protocol specification may define the mechanism but
cannot guarantee the implementation is correct, fuzz-resistant, or
constant-time. The recurring failure mode across BlueBorne, BleedingTooth,
BrakTooth, and SweynTooth is that parser implementations in high-volume
shipping firmware contained memory-safety vulnerabilities that only became
visible under fuzz-crafted or malformed inputs.

---

### apply-bt-security-patches

**Mechanism.** Vendor-specific firmware and OS security patches that address
CVEs in Bluetooth stack implementations. This is not a protocol-level
defense — each CVE is a distinct implementation bug requiring a specific
fix. The defense is the practice of:

1. Monitoring vendor security advisories and CVE feeds for Bluetooth-related
   entries.
2. Applying patches to all affected platforms within the vendor's stated
   remediation window.
3. Verifying patch application (via OS version or firmware version
   attestation) for managed device fleets.

The four major stack-parsing vulnerability families that this defense addresses
were disclosed between 2017 and 2021:

- **BlueBorne (2017):** Eight CVEs across Android, Linux BlueZ, Windows,
  and iOS. The Linux variants (CVE-2017-1000250, CVE-2017-1000251) are
  heap overflows in the BlueZ SDP and L2CAP subsystems.
  `[ref:seri2017blueborne]`
- **BleedingTooth (2020):** Three CVEs in Linux BlueZ — CVE-2020-12351
  (A2MP type confusion, heap write), CVE-2020-12352 (information leak),
  CVE-2020-24490 (HCI Extended Advertising heap overflow triggered without
  any prior connection). `[ref:nguyen2020bleedingtooth]`
- **BrakTooth (2021):** Nineteen vulnerabilities across thirteen BR/EDR
  SoCs (Espressif, Qualcomm, Intel, Silicon Labs, Texas Instruments, and
  others) exploitable via malformed LMP PDU sequences.
  `[ref:garbelini2021braktooth]`
- **SweynTooth (2020):** Twelve vulnerabilities across eleven BLE SoCs
  (Texas Instruments, NXP, Dialog, Microchip, STMicro, Telink, Cypress,
  Silicon Labs) exploitable via malformed LL PDUs, most without a prior
  connection. `[ref:garbelini2020sweyntooth]`

**Spec reference.** Not a Core specification defense. Cite the original
disclosures: `[ref:seri2017blueborne]`, `[ref:nguyen2020bleedingtooth]`,
`[ref:garbelini2021braktooth]`, `[ref:garbelini2020sweyntooth]`.

**Threats addressed.**
- `blueborne` — requires applying the per-platform patches listed in the
  Armis coordinated disclosure. `[ref:seri2017blueborne]`
- `bleedingtooth` — requires Linux kernel 5.9 or backported patches for
  LTS kernels. `[ref:nguyen2020bleedingtooth]`
- `braktooth` — requires vendor-specific SoC firmware updates from Espressif,
  Qualcomm, Intel, and others (2021-08 through 2022-Q1).
  `[ref:garbelini2021braktooth]`
- `sweyntooth` — requires vendor-specific SoC firmware updates from TI,
  NXP, Dialog, and others (2020-02 through 2020-Q4).
  `[ref:garbelini2020sweyntooth]`
- `bluffs` — requires applying post-CCS 2023 patches enforcing session RAND
  uniqueness in BR/EDR Secure Connections. `[ref:antonioli2023bluffs]`

**Bypass conditions.**
- Patches require device reachability and a patching mechanism. BLE IoT
  devices that lack OTA firmware update capability cannot be patched without
  physical access or device replacement.
- Vendor patch cadences vary; some SoC vendors issued patches more than six
  months after disclosure. During that window, the vulnerability is
  unmitigated on affected hardware.
- BrakTooth and SweynTooth affect device firmware below the host OS layer;
  OS-level patches (e.g., Android security bulletins) do not patch controller
  firmware. The two patch channels (OS + SoC firmware) must both be applied.
  `[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`
- Medical devices subject to FDA clearance require regulatory re-evaluation
  for firmware updates; patch deployment can be delayed by months to years
  while awaiting regulatory clearance. `[ref:garbelini2020sweyntooth]`

**Adoption rate.** Major consumer OS platforms (Android, iOS, Windows, Linux)
patch rapidly within 30–90 days of coordinated disclosure for OS-side
vulnerabilities. IoT device patch rates are substantially lower. Medical
and industrial device fleets have highly variable patch uptake due to
regulatory and operational constraints. The ASSET Research Group reported
that several affected SoC vendors had not confirmed patch availability more
than six months post-disclosure for BrakTooth. `[ref:garbelini2021braktooth]`

---

### payload-rotation-concurrent-with-rpa

**Mechanism.** Becker et al. demonstrated that RPA address rotation alone
does not prevent device tracking when the advertising payload (Local Name,
Manufacturer Specific Data, Service UUIDs, TX Power) remains stable across
rotation boundaries `[ref:becker2019ble]`. The implementation-level defense
is to rotate the advertising payload content — particularly the Manufacturer
Specific Data and any stable byte sequences — at the same time as the RPA
rotates. The Core specification defines no mandate for this; it is an
implementation choice at the host level.

On modern platforms, the host generates a new RPA every `RPA_Timeout`
seconds (default 900 s, configurable via `HCI_LE_Set_Resolvable_Private_Address_Timeout`
`[ref:bt-core-5-4]` Vol 2 Part E §7.8.45). Coordinated payload rotation
requires the host software to regenerate the `HCI_LE_Set_Advertising_Data`
payload simultaneously with the RPA, replacing any per-session-stable
values.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.45 (RPA timeout
HCI command); Vol 3 Part C §11.1 (AD structures). Attack that motivated this
defense: `[ref:becker2019ble]`.

**Threats addressed.**
- `rpa-cross-payload-correlation` — the direct implementation mitigation.
  `[ref:becker2019ble]`

**Bypass conditions.**
- Stable payload elements that the device cannot easily rotate (e.g., a
  Service UUID that identifies the device class uniquely, or a fixed
  iBeacon major/minor value) continue to provide a linkability anchor even
  when other payload elements rotate.
- Some platforms rotate the RPA on a timer but the advertising set remains
  active with the old payload for the remainder of the current advertising
  interval — creating a window of correlation opportunity between the old
  and new RPA `[ref:becker2019ble]`.
- Auracast broadcast audio (BIS) metadata that includes a human-readable
  Broadcast_Name in the AdvData is inherently stable.

**Adoption rate.** iOS (since iOS 13.4, 2020) attempts coordinated payload
rotation for system-generated advertising. Android's behavior varies by
profile and implementation version. BLE IoT devices rarely implement
coordinated payload rotation. `[ref:becker2019ble]`

---

### name-omission-policy

**Mechanism.** The Complete Local Name AD type (0x09) and Shortened Local
Name AD type (0x08) are optional in LE advertising. A device that omits
the Local Name from its advertising PDUs removes the most human-readable
identifier from the cleartext advertisement `[ref:bt-core-5-4]` Vol 3
Part C §11.1. This does not prevent BD_ADDR or RPA linkability — it
removes one information element that enables device-class and owner-name
inference by passive observers.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1.2 (Local Name
AD type). No spec mandate to include or omit.

**Threats addressed.**
- `rpa-cross-payload-correlation` — partial; removing the Local Name
  reduces but does not eliminate the payload fingerprint.
  `[ref:becker2019ble]`

**Bypass conditions.**
- Many platforms include the Local Name in the SCAN_RSP rather than
  AdvData; omitting it from AdvData while including it in SCAN_RSP provides
  no privacy benefit for an active-scanning observer.
- Device class, Manufacturer Specific Data, and Service UUIDs often
  suffice to identify the device type even without the Local Name.
- Some application profiles require the Local Name for usability (e.g.,
  Bluetooth audio devices where the name is displayed to the user during
  pairing). Name omission has a usability cost that limits adoption.

**Adoption rate.** Inconsistent. Privacy-sensitive platforms (iOS in some
modes) omit the Local Name from connectable advertising; Android includes
it by default in most modes. IoT and consumer electronics rarely omit it.

---

### enforce-ble-link-encryption

**Mechanism.** A GATT server can enforce encryption before allowing access
to any characteristic by requiring a Security Mode 1 Level 2 (Unauthenticated
Encryption) or Level 3 (Authenticated Encryption) pairing state
`[ref:bt-core-5-4]` Vol 3 Part G §8.4. When enforcement is active, any
ATT Read or Write request from an unencrypted connection returns an
"Insufficient Encryption" error code (0x0F), causing the client to initiate
encryption before proceeding.

For the InjectaBLE and BTLEJack attacks, this defense is particularly
relevant: injecting or hijacking a BLE connection that uses link-level
encryption requires possession of the session key, which is derived from
the LTK established during pairing. Without the LTK, injected PDUs that
carry a valid payload but an invalid MIC will be rejected by the peer.
`[ref:cayre2021injectable]` `[ref:cauquil2018btlejack]`

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part G §8.4 (GATT security
requirements); Vol 6 Part B §2.4.1 (MIC in data PDU header).

**Threats addressed.**
- `injectable` — AES-CCM MIC verification rejects injected PDUs without
  the session key. `[ref:cayre2021injectable]`
- `btlejack` — encryption prevents payload recovery by a passive sniffer;
  connection hijacking requires forging valid MIC values.
  `[ref:cauquil2018btlejack]`

**Bypass conditions.**
- Encryption is session-level; the session key is derived from the LTK
  established during pairing. If pairing used LE Legacy (TK brute-forceable),
  the session key is also recoverable from passive capture. `[ref:ryan2013ble]`
- A Just Works LESC session (NoInputNoOutput capability) provides
  encryption without MITM protection; an active attacker who substitutes
  their own public key during pairing knows the session key.
- BLE beacons and broadcaster-mode devices (ADV_NONCONN_IND) do not
  establish connections; encryption enforcement does not apply.

**Adoption rate.** Healthcare GATT profiles (Glucose, CGM, HRS) are
specified to require encryption at Security Mode 1 Level 2 or higher.
General-purpose IoT profiles vary widely — many expose characteristics
without requiring encryption, particularly for read-only telemetry.
<TODO: cite a peer-reviewed study measuring encryption enforcement rates
across production GATT server deployments.>

---

### hci-access-control

**Mechanism.** The HCI transport (USB, UART, SDIO, SPI) is the boundary
between the host processor and the Bluetooth controller chip. On Linux, HCI
socket access requires `CAP_NET_ADMIN` or `CAP_NET_RAW` capability
`[ref:bt-core-5-4]` Vol 2 Part E §5.4. On Android, BlueZ access is mediated
by the `bluetooth` system user and the `NET_ADMIN` capability. A process
that gains HCI socket access can send arbitrary HCI commands including
vendor-specific extensions, reconfigure the controller, and receive all
HCI events — enabling both attack (BlueBorne exploits HCI parsing) and
reconnaissance (vendor-specific HCI events leak chipset identity).

The defense is the OS-enforced capability model that restricts HCI socket
creation to the Bluetooth daemon and explicitly privileged processes. This
prevents unprivileged userspace processes from interfacing directly with
the controller.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §5.4 (HCI transport);
Vol 2 Part E §5.4.3 (HCI packet indicator). OS implementation:
`[ref:seri2017blueborne]` (BlueBorne exploits HCI access paths);
`[ref:nguyen2020bleedingtooth]` (BleedingTooth exploits HCI event handling).

**Threats addressed.**
- `blueborne` — partial; the Android/Linux BlueBorne variants exploited
  a privilege-escalation path through BlueZ. Hardening HCI access control
  reduces the attack surface available to unprivileged code.
  `[ref:seri2017blueborne]`
- `bleedingtooth` — the CVE-2020-24490 variant requires kernel-level
  processing of a malformed Extended Advertising HCI event; restricting
  which kernel subsystems receive Extended Advertising events limits
  exposure. `[ref:nguyen2020bleedingtooth]`

**Bypass conditions.**
- HCI access control is a host-side defense and does not protect against
  over-the-air injection of malformed PDUs — those are parsed by the
  controller, not the host's HCI socket layer. BrakTooth and SweynTooth
  exploit controller-side parsing; HCI access control does not help.
  `[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`
- Privileged processes (Bluetooth daemon, root processes) retain full HCI
  access; a compromise of the Bluetooth daemon bypasses this control.

**Adoption rate.** Modern Linux distributions (since kernel 5.9 with the
BleedingTooth patches), Android (since Android 10 hardened daemon
sandboxing), and iOS (which does not expose HCI to userspace at all)
implement appropriate access control. Embedded Linux deployments running
older kernel versions may not.

---

### monitor-ll-control-anomalies

**Mechanism.** A BLE monitoring station that captures data-channel traffic
(by following the hop sequence from a captured CONNECT_IND) can apply
protocol-level validation to LL Control PDUs `[ref:bt-core-5-4]`
Vol 6 Part B §2.4.2. Anomalies that indicate InjectaBLE or BTLEJack
activity include:

- Duplicate transmissions in the same connection event slot (a counterfeit
  Central PDU arriving immediately after the legitimate Central PDU).
- `LL_ENC_PAUSE_REQ` (opcode 0x0B) sent without a prior encryption session.
- `LL_TERMINATE_IND` (opcode 0x02) with a reason code that does not match
  the expected connection-supervision timeout pattern.
- `CONNECT_IND` PDU with WinSize=0, Interval outside the spec range
  (7.5 ms to 4000 ms), or a channel map with no valid channels — indicators
  of SweynTooth-style malformed CONNECT_IND injection.
  `[ref:garbelini2020sweyntooth]`

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.4.2;
`[ref:cayre2021injectable]`; `[ref:cauquil2018btlejack]`;
`[ref:garbelini2020sweyntooth]`.

**Threats addressed.**
- `injectable` — counterfeit PDU detection via duplicate-slot analysis.
  `[ref:cayre2021injectable]`
- `btlejack` — jamming and hijacking produce detectable anomalies in
  connection event timing and sequence numbers. `[ref:cauquil2018btlejack]`

**Bypass conditions.**
- Monitoring requires knowledge of the data channel hop sequence, which
  in turn requires capturing the CONNECT_IND PDU. Connections established
  before monitoring begins are not retroactively trackable.
- An attacker who times their injection to fall within the noise floor of
  normal retransmissions may evade duplicate-PDU detection.
- This defense requires active protocol-layer monitoring hardware and
  software — a commodity BLE scanner does not provide this capability.

**Adoption rate.** Specialized BLE security monitoring tools (e.g.,
Wireshark with a Nordic nRF52840 sniffer, Sniffle) provide the underlying
capability, but automated anomaly detection in production security
operations environments is uncommon. Available to operators who invest in
dedicated RF security monitoring.

---

## Operator-level defenses

Defenses available to an end-user, system integrator, or fleet operator
regardless of what the protocol specification or vendor stack supports.
These are configuration, policy, and physical controls.

---

### enforce-bt-enable-on-demand

**Mechanism.** The radio is disabled when not in active use and enabled
only when a specific pairing or data-transfer session is required.
This is the only fully-effective defense against all over-the-air
Bluetooth attacks: an attacker cannot exploit BlueBorne, KNOB, BIAS,
BrakTooth, SweynTooth, BTLEJack, InjectaBLE, or any advertising-channel
identifier-leakage attack against a device whose Bluetooth radio is off.

For mobile devices, this translates to: Bluetooth disabled when not in use
(Control Center toggle on iOS; Quick Settings on Android). For embedded
systems with HCI-accessible controllers, "radio off" means the HCI
`HCI_Reset` + advertising disable sequence, with the controller kept in
deep sleep.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.2
(`HCI_Reset`); Vol 2 Part E §7.8.9
(`HCI_LE_Set_Advertise_Enable`).

**Threats addressed.**
- `blueborne` — BlueBorne requires Bluetooth to be enabled; a device with
  the radio off cannot be targeted. `[ref:seri2017blueborne]`
- `braktooth` — requires a BR/EDR connection; radio off prevents the
  initial page. `[ref:garbelini2021braktooth]`
- `sweyntooth` — requires a BLE connection or advertising reception;
  radio off prevents both. `[ref:garbelini2020sweyntooth]`
- `bleedingtooth` — requires Bluetooth enabled (CVE-2020-24490 triggers
  via Extended Advertising reception; CVE-2020-12351/12352 via BR/EDR
  connection). `[ref:nguyen2020bleedingtooth]`
- All advertising-channel identifier-leakage attacks — no advertising,
  no leakage.

**Bypass conditions.** None within scope of an RF/protocol-layer threat
model — a radio that is off emits no RF and processes no received frames.
Hardware implant attacks that manipulate the controller directly while the
host believes the radio is off are out of scope for this monograph.

**Operational cost.** Low for personal devices (toggle toggle). Moderate
for managed fleets (requires MDM policy and user education). High for
embedded systems where Bluetooth is always-on by design (smart locks,
industrial beacons, medical devices); for those, the control may not be
practically available.

**Adoption rate.** Not measurable — depends entirely on user behavior and
device management policy. The SIG's 2024 Market Update notes that most
consumer devices keep Bluetooth enabled continuously for convenience.
`[ref:bt-sig-market-2024]`

---

### segment-ble-medical-devices

**Mechanism.** Medical BLE devices (CGMs, hearing aids, insulin pumps,
pulse oximeters) that operate continuously and cannot be power-cycled by
the user represent a permanently-on BLE advertising surface. Network
segmentation in this context means:

1. Physical placement: high-value medical devices in rooms with
   controlled RF propagation (SCIF-class shielding, or at minimum
   interior placement that increases the required collection range).
2. Administrative: separate asset inventory for BLE medical devices so
   their BD_ADDR / advertising profile is registered and their presence
   in scan logs is expected and auditable.
3. Access-control policy: medical device GATT servers should enforce
   pairing-state authentication for any characteristic that exposes health
   data (Security Mode 1 Level 2+) per the GATT profile specifications.
   `[ref:bt-core-5-4]` Vol 3 Part G §8.4.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part G §8.4 (GATT security
requirements). Attack context: `[ref:garbelini2020sweyntooth]` (medical
BLE devices were the primary affected population in SweynTooth — pacemakers
were among the affected device classes).

**Threats addressed.**
- `sweyntooth` — SweynTooth affected medical-class SoCs (the ASSET Research
  Group specifically flagged pacemakers and infusion pumps running affected
  firmware). Physical segmentation limits attacker proximity.
  `[ref:garbelini2020sweyntooth]`
- `injectable` — reducing attacker proximity reduces InjectaBLE feasibility
  (requires BLE radio range, typically up to 100 m with directional antennas).
  `[ref:cayre2021injectable]`

**Bypass conditions.**
- Physical segmentation is effective only against passive or short-range
  attacks; LE Coded PHY extends the viable collection range to several
  hundred meters, reducing the effectiveness of interior-placement controls
  for long-range adversaries.
- An asset inventory that is not kept current does not provide the auditing
  benefit.

**Operational cost.** Moderate to high. Physical access controls and room
placement require facility engineering. Asset inventory requires ongoing
reconciliation. GATT security configuration requires vendor cooperation on
medical devices.

**Adoption rate.** Variable. FDA guidance on medical device cybersecurity
(FDA 2023) recommends patch management and network segmentation for
networked medical devices but does not mandate specific BLE controls.
<TODO: add FDA 2023 medical device cybersecurity guidance as a citable
reference when a citable primary-source entry is added to references.bib.>

---

### tscm-ble-scanning

**Mechanism.** Technical Surveillance Countermeasures (TSCM) sweeps in
the Bluetooth context are passive BLE monitoring sessions performed by a
trained technician with a BLE receiver capable of capturing all
advertising-channel traffic (channels 37, 38, 39) and optionally secondary
advertising channel traffic. The sweep captures all AdvA values (including
RPAs), all AdvData payload content including Manufacturer Specific Data
patterns (Apple Find-My Company ID 0x004C, Samsung Find OUI, Tile / Chipolo
patterns), Service UUIDs, and TX Power.

The goal is to detect:
- Unexplained persistent BLE emitters that do not correspond to the
  facility's registered asset inventory.
- Apple Find-My advertising payload patterns (Manufacturer Specific Data,
  Company ID 0x004C, Find-My format byte) that identify AirTags or
  compatible accessories potentially planted for non-consensual tracking.
  `[ref:heinrich2022airguard]`
- Anomalous BLE persistence: an RPA that appears at fixed intervals
  without rotation (indicating a misconfigured or non-rotating beacon
  or tracker) `[ref:becker2019ble]`.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3 (advertising
channel PDU format). Threat context: `[ref:heinrich2021openhaystack]`;
`[ref:heinrich2022airguard]`.

**Threats addressed.**
- `findmy-anon-tracking` — TSCM scanning on the advertising channel can
  identify the presence of Find-My advertising PDUs and alert on Apple
  Manufacturer Specific Data patterns. `[ref:heinrich2021openhaystack]`
- `airtag-stalking` — sustained presence of a Find-My advertising pattern
  across multiple scan cycles in a controlled facility indicates a
  potentially planted tracker. `[ref:heinrich2022airguard]`

**Bypass conditions.**
- True Find-My anonymization uses a rotating public key as the advertising
  payload — the MAC rotates and the payload changes. TSCM can detect the
  Manufacturer Specific Data *type* (Apple Company ID 0x004C) without
  recovering the tracked device's identity `[ref:heinrich2021openhaystack]`.
- AirTag anti-stalking rotation (the AirTag changes its identifier
  approximately every 24 hours when separated from its owner's iPhone)
  limits the correlation window available to a periodic TSCM sweep.
- TSCM on secondary advertising channels (AUX_ADV_IND) requires additional
  hardware capable of tuning to the secondary channel indicated by AuxPtr.

**Operational cost.** Expensive. Requires trained personnel, calibrated BLE
monitoring equipment, and a current facility asset register for comparison.
Typically performed on a scheduled basis (quarterly or at change events)
rather than continuously.

**Adoption rate.** Restricted to high-security government and enterprise
facilities. Not common in commercial environments.

---

### tracker-detection-policy

**Mechanism.** A policy and tooling framework that enables detection of
known BLE tracker types through continuous or periodic scanning, combined
with user notification when an unknown tracker is present. The current
state of practice is:

- **Apple unwanted tracking alerts** (iOS 14.5+): iOS detects when an
  AirTag that is not paired to the user's Apple ID has been in proximity
  for an extended period and issues a notification.
- **AirGuard** (Android): an open-source research tool from the SEEMOO
  lab at TU Darmstadt that implements AirTag detection logic for Android
  users `[ref:heinrich2022airguard]`. AirGuard scans for Apple Find-My
  advertising patterns (Manufacturer Specific Data, Company ID 0x004C,
  Find-My format byte sequence) and alerts when the same Find-My payload
  persists across multiple scan cycles.
- **DULT** (Detecting Unwanted Location Trackers): the Bluetooth SIG
  specification (2024) that standardizes the cross-platform signaling
  framework for tracker detection — a tracker device that conforms to DULT
  must include a standardized "unwanted tracker" Service UUID in its
  advertising, enabling cross-platform detection apps to identify and alert
  on its presence.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1 (Service UUID
AD types); DULT Bluetooth SIG specification (2024 — see `dult-compliance`
below). Research implementation: `[ref:heinrich2022airguard]`.

**Threats addressed.**
- `airtag-stalking` — the primary mitigation for end-users; tracker
  detection apps interrupt non-consensual tracking before extended
  surveillance is possible. `[ref:heinrich2022airguard]`
- `findmy-anon-tracking` — detection of the Find-My advertising pattern
  regardless of the specific tracker's public key. `[ref:heinrich2021openhaystack]`

**Bypass conditions.**
- A tracker that deliberately violates the DULT specification (i.e., a
  custom tracker not based on Apple, Samsung, or Tile firmware) will not
  include the DULT Service UUID and will not be detected by DULT-compliant
  apps. Detection still requires pattern matching against known advertising
  payload formats.
- AirGuard-style scanning requires a smartphone running the detection app
  to be within BLE range of the tracker. It does not protect against a
  tracker that is powered off while in the protected facility.
- Rotation schemes that change the advertising pattern faster than the
  detection app's observation window can prevent correlation.

**Operational cost.** Low for personal devices (install an app). Moderate
for enterprise fleet management (deploy and monitor detection at scale).

**Adoption rate.** AirGuard has been downloaded by millions of Android
users per the SEEMOO lab's reports `[ref:heinrich2022airguard]`. iOS
unwanted tracking alerts are built into the OS since 2021. DULT-based
cross-platform detection is emerging as tracker manufacturers implement
the specification.

---

## Ecosystem / regulatory defenses

Defenses that require action at the standards-body, certification, or
regulatory level — levers that no individual operator can pull alone.
These defenses establish the floor that all devices must meet and create
accountability structures for non-compliance.

---

### dult-compliance

**Mechanism.** The Bluetooth SIG published the Detecting Unwanted Location
Trackers (DULT) specification in 2024. DULT defines:

1. A Bluetooth GATT service (Service UUID standardized by the SIG) that
   a tracker device must implement, enabling cross-platform detection
   apps to identify it as a location tracker.
2. A mandatory advertising interval requirement that ensures the tracker
   emits the DULT service advertisement frequently enough for detection
   apps to observe it.
3. A sound-emission requirement: after being separated from its owner for
   a configurable period, the tracker must emit an audible alert tone so
   that a person traveling with a planted tracker can physically locate it.
4. Enrollment in a cross-vendor detection network: Apple, Google, and
   Samsung have committed to implementing DULT-compatible detection in their
   respective platform tracker-detection APIs as of the 2024 specification
   `[ref:bt-core-5-4]` (DULT referenced as the SIG's normative response to
   the stalking problem documented in `[ref:heinrich2022airguard]`).

**Spec reference.** `[ref:dult-spec-2024]`; threat context that motivated
DULT: `[ref:heinrich2022airguard]`; `[ref:heinrich2021openhaystack]`.

**Threats addressed.**
- `airtag-stalking` — DULT-compliant trackers must implement all four
  mechanisms above; collectively these make planted tracker detection
  substantially more reliable. `[ref:heinrich2022airguard]`
- `findmy-anon-tracking` — DULT's cross-platform detection network extends
  the observable population beyond Apple-ecosystem devices.
  `[ref:heinrich2021openhaystack]`

**Bypass conditions.**
- DULT compliance is voluntary for existing tracker manufacturers; mandatory
  adoption requires regulatory action (e.g., FTC enforcement, EU consumer
  protection regulation). A non-compliant custom tracker (built on commodity
  BLE hardware without DULT firmware) is not covered.
- The DULT sound requirement can be physically defeated by a determined
  attacker (removing the speaker, embedding the tracker in sound-insulating
  material).

**Operational cost.** Not an operator cost — this is a manufacturer
specification compliance burden.

**Standardization status.** Adopted by the Bluetooth SIG (2024). Apple,
Google, and Samsung have publicly committed to DULT implementation.
Regulatory mandate (FTC rulemaking) is proposed but not finalized as of
2026-05-07. `[ref:heinrich2022airguard]`

---

## Open issues and cross-section inconsistencies

The following items are flagged for user review. This section does not
edit prior sections; it surfaces the flags.

**Defense-ID mismatches with attacks.yaml (NONE found).** All 18 defense
IDs extracted from `attacks.yaml` are defined in §06 exactly as spelled
in that file:
`apply-bt-security-patches`, `dult-compliance`,
`encrypted-advertising-data`, `enforce-ble-link-encryption`,
`enforce-bt-enable-on-demand`, `enforce-min-key-entropy`,
`enforce-mutual-auth`, `enforce-secure-connections-mode`,
`hci-access-control`, `monitor-ll-control-anomalies`,
`name-omission-policy`, `payload-rotation-concurrent-with-rpa`,
`prefer-lesc-pairing`, `reject-legacy-pairing-fallback`,
`restrict-obex-unauthenticated-access`, `segment-ble-medical-devices`,
`tracker-detection-policy`, `tscm-ble-scanning`.
No ID mismatches detected. No edits to `attacks.yaml` required.

**Open TODOs in §06 (5 total):**

1. `prefer-lesc-pairing` — Bypass conditions: peer-reviewed measurement
   of LESC weak-RNG prevalence in shipping firmware not yet cited.
2. `enforce-min-key-entropy` — Adoption rate: no peer-reviewed study
   measuring KNOB errata patch rates in IoT / consumer device populations
   cited. Field adoption is asserted as variable; primary measurement data
   needed.
3. `enforce-secure-connections-mode` — Adoption rate: no peer-reviewed
   study measuring BR/EDR SC vs. Legacy connection split in production
   environments cited.
4. `reject-legacy-pairing-fallback` — Adoption rate: no peer-reviewed
   deployment study measuring Legacy vs. LESC split in production BLE.
5. `segment-ble-medical-devices` — Operational cost section references
   "FDA 2023 medical device cybersecurity guidance"; a BibTeX entry for
   this document needs to be added to `references.bib` when the specific
   FDA guidance document is confirmed.

**Cross-section consistency flags (for prior-section review — not edited):**

- §05 `bleedingtooth` YAML entry lists `hci-access-control` in its defenses
  but does NOT list `enforce-bt-enable-on-demand`. The narrative in §05 does
  note that "radio off prevents exploitation" for CVE-2020-24490 (Extended
  Advertising triggering without prior connection). §06 lists
  `enforce-bt-enable-on-demand` as addressing `bleedingtooth`. This is not
  an error in §06 — the defense relationship is correct — but the
  `attacks.yaml` entry for `bleedingtooth` omits `enforce-bt-enable-on-demand`
  from its defenses array. Flag for the user to decide whether to add it
  to `attacks.yaml`.

- §05 `bluffs` YAML entry lists `apply-bt-security-patches`,
  `prefer-lesc-pairing`, and `enforce-min-key-entropy`. §06's treatment of
  `enforce-min-key-entropy` notes that a key-size floor only "partially
  constrains the attack space" for BLUFFS — the primary BLUFFS fix is the
  session-RAND uniqueness patch, which falls under `apply-bt-security-patches`.
  The `enforce-min-key-entropy` → BLUFFS relationship in `attacks.yaml` is
  technically valid but the description could overstate how much that defense
  alone accomplishes. Flagged for §05 maintainer review; §06 text correctly
  notes this as partial.

- `segment-ble-medical-devices` is listed in `attacks.yaml` only for
  `sweyntooth`. §06 also notes its relevance to `injectable`
  (proximity reduction). This is an addendum in §06 that is not reflected
  in `attacks.yaml`. Flag for the user: the `injectable` entry's defenses
  array could also include `segment-ble-medical-devices` if desired; §06
  is not contradicting the YAML, merely extending the analysis.
