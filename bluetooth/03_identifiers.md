# 3. Identifiers

Every uniquely-identifying field a passive or semi-passive observer can
extract from the Bluetooth stack. Each entry is a privacy-relevant leak
candidate; the structured mirror in [`identifiers.yaml`](identifiers.yaml)
is the source of truth for downstream tooling. §02 established where each
field lives physically; this section documents what each field discloses
and the consequence of that disclosure.

---

## Identifier index

| Tag | Field | Stability | Privacy class | Spec ref |
|---|---|---|---|---|
| `bd-addr` | BD_ADDR | permanent | strong | `[ref:bt-core-5-4]` Vol 2 Part B §6.4 |
| `lap` | LAP (Lower Address Part) | permanent | linkable | `[ref:bt-core-5-4]` Vol 2 Part B §6.3 |
| `uap` | UAP (Upper Address Part) | permanent | linkable | `[ref:bt-core-5-4]` Vol 2 Part B §6.4 |
| `nap` | NAP (Non-significant Address Part) | permanent | weak | `[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4 |
| `class-of-device` | Class of Device (CoD) | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4 |
| `bd-friendly-name` | Friendly Name (EIR / Remote Name) | pseudo-static | context-dependent | `[ref:bt-core-5-4]` Vol 3 Part C §8.3 |
| `eir-service-uuids` | EIR Service UUID list | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 3 Part C §8 |
| `eir-manufacturer-data` | EIR Manufacturer Specific Data | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 3 Part C §8.1.4 |
| `clock-offset` | Clock Offset (CLK27-2) | per-session | weak | `[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4 |
| `lmp-version` | LMP version + manufacturer ID | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 2 Part C §4.36 |
| `le-public-address` | Public Device Address | permanent | strong | `[ref:bt-core-5-4]` Vol 6 Part B §1.3.1 |
| `le-random-static` | Random Static Address | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §1.3.2.1 |
| `le-rpa` | Resolvable Private Address (RPA) | rotating | context-dependent | `[ref:bt-core-5-4]` Vol 6 Part B §1.3.2.2 |
| `le-non-resolvable-private` | Random Non-Resolvable Private Address | rotating | strong | `[ref:bt-core-5-4]` Vol 6 Part B §1.3.2.3 |
| `le-irk` | Identity Resolving Key (IRK) | permanent | strong | `[ref:bt-core-5-4]` Vol 3 Part H §3.6.1 |
| `le-access-address` | LE Connection Access Address | per-session | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1 |
| `le-target-address` | TargetA in ADV_DIRECT_IND | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.2 |
| `le-initiator-address` | InitA in CONNECT_IND | rotating | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1 |
| `le-scanner-address` | ScanA in SCAN_REQ | rotating | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.2.1 |
| `le-local-name` | Local Name AD type | pseudo-static | context-dependent | `[ref:bt-core-5-4]` Vol 3 Part C §11.1 |
| `le-service-uuids` | Service UUID AD types | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 3 Part C §11.1 |
| `le-manufacturer-data` | Manufacturer Specific Data AD type | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 3 Part C §11.1 |
| `le-tx-power` | TX Power Level AD type | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 3 Part C §11.1 |
| `le-channel-map` | Channel Map in CONNECT_IND | per-session | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1 |
| `le-conn-params` | Connection Parameters in CONNECT_IND | per-session | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1 |
| `le-feature-set` | LE Feature Bitmask (LL_FEATURE_REQ/RSP) | permanent | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.4.2 |
| `le-llid-pattern` | LLID + NESN/SN traffic-pattern fingerprint | per-frame | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.4.1 |
| `le-advertising-set-id` | ADI SID in extended advertising | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.4.9 |
| `le-cte-info` | CTEInfo (direction-finding antenna pattern) | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.3.4.9 |
| `le-audio-bis-id` | BIS index in BIG | per-session | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.7 |
| `le-audio-broadcast-id` | Broadcast_ID (24-bit) | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2 |
| `le-audio-broadcast-code` | Broadcast_Code (128-bit encryption key) | permanent | strong | `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2 |
| `le-audio-cis-id` | CIS_ID + CIG_ID | per-session | weak | `[ref:bt-core-5-4]` Vol 6 Part B §2.6 |
| `mesh-unicast-address` | Mesh Unicast Address | permanent | linkable | `[ref:bt-core-5-4]` Vol 3 Part S §3.4.2 |
| `mesh-network-id` | Network ID and NID prefix | pseudo-static | linkable | `[ref:bt-core-5-4]` Vol 3 Part S §3.8.6 |
| `mesh-iv-index` | IV Index | pseudo-static | weak | `[ref:bt-core-5-4]` Vol 3 Part S §3.8.4 |
| `hci-vendor-fingerprint` | HCI_Read_Local_Version_Information response | permanent | linkable | `[ref:bt-core-5-4]` Vol 2 Part E §7.4.1 |
| `hci-vendor-specific-events` | Vendor-specific HCI events (0xFF) | permanent | weak | `[ref:bt-core-5-4]` Vol 2 Part E §5.4.4 |

---

## BR/EDR identifiers

### BD_ADDR — Bluetooth Device Address

**Encoding.** BD_ADDR is the 48-bit globally unique device address defined
in Core 5.4 Vol 2 Part B §6.4 `[ref:bt-core-5-4]`. It is organized as three
sub-fields: NAP (16-bit Non-significant Address Part, upper two bytes of OUI),
UAP (8-bit Upper Address Part, lower byte of OUI), and LAP (24-bit Lower
Address Part, device-specific portion). The full address is disclosed in the
FHS packet (Vol 2 Part B §6.5.1.4) during inquiry response. The LAP alone is
present in the Access Code sync word on every baseband packet; the UAP is
reconstructable from the Header Error Check value (see UAP below).

BD_ADDR follows the IEEE 802 globally-unique 48-bit MAC address format
`[ref:bt-core-5-4]` Vol 2 Part B §6.4. The upper 24 bits (NAP + UAP) form
the OUI, which is registered with the IEEE `[ref:bt-assigned-numbers]`. A
public IEEE OUI lookup reveals the chipset or device manufacturer in the
majority of cases.

**Stability.** Permanent. BD_ADDR is burned into the controller at manufacture
(or factory-provisioned into OTP). It does not change across power cycles,
resets, or firmware updates `[ref:bt-core-5-4]`.

**Linkability.** BD_ADDR cross-links to:

- The IEEE OUI registry `[ref:bt-assigned-numbers]` (vendor identification
  from the upper 24 bits).
- Any FHS-derived clock offset observation (same device will present the same
  BD_ADDR with a monotonically advancing clock offset).
- The BR/EDR frequency-hop sequence, which is a deterministic function of the
  LAP. An observer who has recovered the BD_ADDR can predict the full hop
  sequence and follow the piconet across frequency hops `[ref:bt-core-5-4]`.
- A paired Wi-Fi MAC address on the same chipset: many dual-radio chipsets
  appear to assign BD_ADDR and Wi-Fi MAC from the same OUI block with the
  last byte differing by a small fixed offset. This cross-protocol linkage
  is widely reported but lacks a peer-reviewed primary source quantifying
  the offset distribution across chipset families. The claim is scoped as
  an open research question in §09 OQ-09 ("Cross-protocol identifier
  rotation discipline lacks a coordination forum"); §03 does not assert
  the linkage as established fact.

**Privacy class.** Strong. BD_ADDR is a permanent, globally unique identifier
that functions identically to a serial number. Any observer who captures a
single inquiry response has recorded the device's permanent identity.

**Operator control.** BR/EDR has no standardized address rotation mechanism.
The only operator-side control is to disable inquiry scan (non-discoverable
mode), which prevents FHS disclosure to new inquirers but does not prevent
identification by a device that already knows the BD_ADDR and can page it
directly. Cross-reference `04_emission_controls.md` for the inquiry-scan
controls available at the OS/HCI level.

**Known leakage incidents.** Antonioli et al. showed that BD_ADDR is available
in the clear at every stage of BR/EDR inquiry and connection, and that it is
exposed during LMP negotiation as a stable tracking handle `[ref:antonioli2020bias]`.
BlueBorne exploited knowledge of BD_ADDR as the prerequisite for an
unauthenticated remote code-execution attack path `[ref:seri2017blueborne]`.

---

### LAP — Lower Address Part

**Encoding.** The Lower Address Part is the lower 24 bits of BD_ADDR and
appears in two distinct over-the-air contexts `[ref:bt-core-5-4]` Vol 2
Part B §6.3. First, it is encoded into the 64-bit Sync Word of the Device
Access Code (DAC) via a BCH(255,240) derivation, making the LAP recoverable
from every piconet Access Code without any pairing. Second, the full LAP is
transmitted in cleartext in the FHS packet body (Vol 2 Part B §6.5.1.4).

**Stability.** Permanent. The LAP is the lower portion of a permanently
assigned address.

**Linkability.** The LAP is the primary recovery mechanism for BD_ADDR before
a full FHS is observed. An adversary who captures piconet Access Codes can
reconstruct the LAP. Combined with the UAP (recoverable from the HEC value)
and the NAP (from any FHS), the observer assembles the full 48-bit BD_ADDR
from fragments `[ref:bt-core-5-4]`.

**Privacy class.** Linkable. The LAP alone does not globally uniquely identify
the device (multiple devices could share a LAP), but it uniquely identifies
a device within any locally observable set and enables hop-sequence
prediction.

**Operator control.** No operator control over LAP emission is available in
the BR/EDR specification. LAP appears in every baseband Access Code on every
packet; suppressing it requires complete radio silence. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** LAP-derived Access Code recovery is the first
step in classical BR/EDR passive reconnaissance. The LAP's presence in the
Access Code is a fundamental and documented property of the protocol
`[ref:bt-core-5-4]`.

---

### UAP — Upper Address Part

**Encoding.** The Upper Address Part is the 8-bit lower byte of the OUI
(bits 24–31 of BD_ADDR) `[ref:bt-core-5-4]` Vol 2 Part B §6.4. It is not
directly transmitted in the Access Code or the Packet Header, but it is
embedded as the initialization value for the 8-bit Header Error Check (HEC)
in the Packet Header (Vol 2 Part B §6.4). An observer who captures enough
packets from a piconet can recover the UAP by brute-forcing the 8-bit HEC
initialization seed — a 256-value search that is computationally trivial
`[ref:bt-core-5-4]`.

**Stability.** Permanent.

**Linkability.** UAP completes the OUI when combined with the NAP. The full
24-bit OUI (NAP:UAP) is an IEEE-registered value; an OUI lookup reveals the
device's controller manufacturer. Combined with the LAP (from the Access
Code), UAP bridges the gap to full BD_ADDR recovery without requiring a
complete FHS observation.

**Privacy class.** Linkable. UAP is recoverable passively from Packet Headers
without any active exchange; it enables vendor identification and full BD_ADDR
reconstruction.

**Operator control.** No operator control. The HEC initialization seed is a
mandatory function of the BD_ADDR and is not configurable `[ref:bt-core-5-4]`.

**Known leakage incidents.** UAP recovery from HEC values is part of the
standard passive-analysis workflow for BR/EDR monitoring tools; it is
documented in the Ubertooth project and related open-source Bluetooth
sniffing literature.

---

### NAP — Non-significant Address Part

**Encoding.** The Non-significant Address Part is the upper 16 bits of
BD_ADDR (bits 32–47), corresponding to the top two bytes of the OUI
`[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4. The NAP is only transmitted in
the FHS packet body; it is not present in the Access Code or Packet Header.
The name "Non-significant" is historical and does not imply the field carries
no information — it carries the upper portion of the manufacturer OUI.

**Stability.** Permanent.

**Linkability.** Combined with the UAP, the NAP completes the 24-bit OUI
which maps to a registered vendor `[ref:bt-assigned-numbers]`. The NAP is
exposed only in the FHS, meaning a device in non-discoverable mode will not
leak the NAP to new inquirers. However, it will have already leaked the LAP
via the Access Code and the UAP via the HEC in any piconet it participates in.

**Privacy class.** Weak. The NAP alone narrows the population to a
manufacturer's OUI block but does not uniquely identify a device.

**Operator control.** Discoverable-mode controls govern FHS emission.
Cross-reference `04_emission_controls.md` for inquiry-scan controls.

**Known leakage incidents.** No dedicated incident record for NAP in
isolation; its privacy impact is subsumed into the BD_ADDR leakage discussion.

---

### Class of Device — CoD

**Encoding.** The 24-bit Class of Device (CoD) field is carried in the FHS
packet body (Vol 2 Part B §6.5.1.4) and in the Extended Inquiry Response
(EIR) `[ref:bt-core-5-4]` Vol 3 Part C §8.1.6. The CoD is organized as:

- Service Class (bits 23–13, 11 bits): bitmask of service capabilities
  (Information, Telephony, Audio, Object Transfer, Capturing, Rendering,
  Networking, Positioning, Limited Discoverable Mode).
- Major Device Class (bits 12–8, 5 bits): broad category (Computer, Phone,
  LAN/Network AP, Audio/Video, Peripheral, Imaging, Wearable, Toy, Health,
  Uncategorized).
- Minor Device Class (bits 7–2, 6 bits): sub-category within the Major class.

The allocation of CoD values is defined in Bluetooth Assigned Numbers
`[ref:bt-assigned-numbers]`.

**Stability.** Pseudo-static. The CoD is typically set by the device
manufacturer or by firmware configuration and does not change unless firmware
or profile configuration changes. Some devices allow the CoD to be set
programmatically via HCI `[ref:bt-core-5-4]`.

**Linkability.** The CoD narrows the device type significantly. A CoD
indicating Health/Glucose Meter combined with a manufacturer OUI fingerprints
a specific medical device model. The combination of CoD major/minor class and
OUI provides a highly discriminating fingerprint for many device categories.

**Privacy class.** Weak. The CoD identifies the device type and service set
but does not alone uniquely identify a specific device instance. Combined
with BD_ADDR, it contributes to a strong identifier.

**Operator control.** The CoD is set via the HCI_Write_Class_of_Device
command `[ref:bt-core-5-4]` Vol 2 Part E. An operator can modify the CoD
to misrepresent the device class, though doing so may break profile
compatibility. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** CoD-based device classification is a standard
technique in Bluetooth scanning tools. Health-device CoD values (e.g., the
Health major class with Glucose Meter or Blood Pressure Monitor minor class)
constitute a category-level health-status disclosure for the bearer — a
privacy consequence of deployment practice rather than a protocol defect.
No CVE record exists for CoD disclosure; it is an intended protocol feature.

---

### Friendly Name — EIR / Remote_Name_Request

**Encoding.** The device friendly name is carried in two forms. In the
Extended Inquiry Response (EIR), the Complete Local Name or Shortened Local
Name AD-type fields (AD types `0x09` and `0x08` respectively) transmit
the device name in the inquiry-response exchange `[ref:bt-core-5-4]`
Vol 3 Part C §8.3. For devices that do not support EIR, the host can obtain
the name by sending a Remote_Name_Request (HCI command Vol 2 Part E §7.1.19),
which triggers a paging sequence and returns the name from the target's
baseband `[ref:bt-core-5-4]`.

**Stability.** Pseudo-static. The friendly name is typically set at pairing
time by the device owner or by the manufacturer. It does not change
automatically, and many users never change the factory default (which often
includes the device model and sometimes the user's personal name, such as
"Jane Smith's iPhone" — the name is illustrative and synthetic).

**Linkability.** A user-set friendly name that includes the owner's personal
name provides direct PII linkage. A model-default name without customization
still narrows the device class. The friendly name additionally cross-links to:

- Wi-Fi hotspot SSIDs: a phone named "User's iPhone" over Bluetooth is
  likely to broadcast a Wi-Fi hotspot SSID of the same string.
- mDNS hostnames, which are frequently set from the same device name.
- OSINT databases: Becker et al. noted that user-assigned names frequently
  match usernames in other contexts `[ref:becker2019ble]`.

**Privacy class.** Context-dependent. A factory-default model name is weak
(narrows device type); a user-customized name containing the owner's identity
is a strong identifier and constitutes direct PII disclosure.

**Operator control.** The name can be set and cleared via HCI at the host
layer. Setting the name to an empty string or a non-identifying value is the
principal control. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** Becker et al. observed that personal names in
Bluetooth advertising data were a significant source of cross-session linkage
in their passive monitoring study `[ref:becker2019ble]`. A rotating RPA with
a stable user-assigned name defeats the privacy protection that address
rotation is designed to provide.

---

### EIR Service UUIDs — service capability disclosure

**Encoding.** The Extended Inquiry Response (EIR) payload (Vol 3 Part C §8)
can include one or more Service UUID AD structures `[ref:bt-core-5-4]`. For
BR/EDR, these are 16-bit Bluetooth SIG-assigned UUIDs (e.g., 0x111E =
Hands-Free Profile, 0x110B = Audio Sink, 0x1108 = Headset) registered in
Bluetooth Assigned Numbers `[ref:bt-assigned-numbers]`. The EIR is transmitted
as part of the inquiry response, visible to any passive observer on the
inquiry-scan channels.

**Stability.** Pseudo-static. The service set is determined by which profiles
the firmware supports and which services the host exposes; it changes only
with firmware or software updates.

**Linkability.** The combination of CoD + OUI + service UUIDs constitutes a
fine-grained device-class fingerprint. Specific service UUID combinations are
characteristic of specific device models. For example, a device advertising
Phonebook Access Profile (0x1130) + Hands-Free Profile (0x111E) + A2DP
Source (0x110A) is consistent with a smartphone acting as a hands-free head
unit `[ref:bt-assigned-numbers]`.

**Privacy class.** Weak. Service UUIDs identify capability set and narrow the
device class but do not alone uniquely identify a device instance.

**Operator control.** The EIR payload is constructed by the host via
HCI_Write_Extended_Inquiry_Response `[ref:bt-core-5-4]` Vol 2 Part E. The
operator can omit service UUIDs from the EIR. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; service-UUID-based device
fingerprinting is a documented passive-reconnaissance technique.

---

### EIR Manufacturer Specific Data — cross-protocol linkability surface

**Encoding.** The EIR payload supports a Manufacturer Specific Data field
(AD type `0xFF` in the EIR context, Vol 3 Part C §8.1.4 `[ref:bt-core-5-4]`)
with a 16-bit Company Identifier prefix registered in Bluetooth Assigned
Numbers `[ref:bt-assigned-numbers]`. The remaining bytes are vendor-defined.

**Stability.** Pseudo-static. The content is set by the device firmware and
typically does not change across sessions.

**Linkability.** The Company Identifier maps to a registered vendor, enabling
manufacturer identification without OUI lookup. The vendor-specific payload
frequently includes firmware version strings, device sub-model identifiers, or
capability bitmasks that further narrow the device class. A dual-mode device
that includes the same Company Identifier and payload structure in both BR/EDR
EIR and LE Manufacturer Specific Data can be cross-linked across the two
air interfaces `[ref:bt-assigned-numbers]`.

**Privacy class.** Linkable. The vendor-specific payload content determines
the privacy impact; at minimum it enables vendor identification; at worst it
discloses a device serial number or user-correlated data.

**Operator control.** The EIR payload is writeable via HCI. Stripping
Manufacturer Specific Data from the EIR is possible if the host firmware
allows it. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** Apple's Continuity protocol encodes device state
(battery level, call status, model identifier) in Manufacturer Specific Data
in both BR/EDR EIR and LE advertising PDUs. Heinrich et al. analyzed these
payloads and showed they enable device tracking and state monitoring
`[ref:heinrich2021openhaystack]`.

---

### Clock Offset — CLK27-2

**Encoding.** The 26-bit clock offset field CLK27-2 (bits 27–2 of the native
Bluetooth clock) is transmitted in the FHS packet body `[ref:bt-core-5-4]`
Vol 2 Part B §6.5.1.4. The Bluetooth native clock runs at 3.2 kHz (312.5 µs
per tick); CLK27-2 covers ticks 2–27, representing the current clock position
with approximately 312.5 µs resolution. The HCI_Read_Clock command
(Vol 2 Part E §7.5.6) allows a host to read both its own clock and the
estimated clock of a connected peer `[ref:bt-core-5-4]`.

**Stability.** Per-session in the strict sense (the clock advances
continuously), but the clock offset relative to a fixed reference is stable
and monotonically advancing. A device re-encountered after an absence will
present a predictably larger clock offset, confirming identity.

**Linkability.** The clock offset serves as a soft re-identification signal.
If a device cannot be identified by BD_ADDR but its advertised clock offset
is consistent with the expected elapsed time since the last observation, the
clock offset helps confirm whether the new address corresponds to a previously
observed device. The clock offset also enables prediction of the device's
page-scan window timing, which can accelerate a directed-page attempt
`[ref:bt-core-5-4]`.

**Privacy class.** Weak. The clock offset alone is not sufficient to uniquely
identify a device, but it is a corroborating signal in conjunction with other
identifiers.

**Operator control.** The clock offset is a mandatory element of the FHS;
it cannot be suppressed without suppressing FHS emission entirely. Controlling
inquiry-scan access (non-discoverable mode) prevents FHS emission to new
inquirers. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** Clock-offset-based fingerprinting has been
documented in IEEE 802.11 contexts as a radio-frequency hardware fingerprinting
technique. In Bluetooth, the mechanism is analogous; the technique is less
widely cited in published literature for Bluetooth specifically.

---

### LMP Version and Manufacturer ID

**Encoding.** The Link Manager Protocol version information is disclosed in
the LMP_version_res PDU (Vol 2 Part C §4.36 `[ref:bt-core-5-4]`), which is
exchanged during connection setup when a host reads version information. The
PDU carries: LMP version (1 byte, indicating the Core spec version supported),
LMP subversion (2 bytes, manufacturer-specific firmware revision), and the
16-bit Company Identifier from Bluetooth Assigned Numbers
`[ref:bt-assigned-numbers]`. The equivalent HCI command
HCI_Read_Remote_Version_Information (Vol 2 Part E §7.4.5) triggers this
exchange over an established connection `[ref:bt-core-5-4]`.

**Stability.** Pseudo-static. The LMP version and Company Identifier change
only with controller firmware updates. The subversion field may change more
frequently but identifies specific firmware builds.

**Linkability.** The Company Identifier directly identifies the controller
manufacturer (the same registry as Manufacturer Specific Data). The LMP
version + subversion combination identifies the controller chipset and firmware
version, which can be correlated with known CVEs for that chipset
`[ref:garbelini2021braktooth]` `[ref:garbelini2020sweyntooth]`.

**Privacy class.** Weak. LMP version identifies chipset family; combined with
BD_ADDR it confirms a specific device's controller vendor.

**Operator control.** LMP_version_res is exchanged only during an established
connection, not during passive scanning. It is not accessible to a passive
listener who does not complete a connection. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** BrakTooth demonstrated that the LMP version
exchange is a vector for fuzzing attacks; the subversion field in
LMP_version_res identifies which specific firmware build is vulnerable
`[ref:garbelini2021braktooth]`. KNOB requires knowledge that the target is
BR/EDR-capable, which is available from the inquiry response before LMP is
reached `[ref:antonioli2019knob]`.

---

## LE air-interface identifiers

### Public Device Address — permanent LE address

**Encoding.** An LE Public Device Address is a 48-bit IEEE-assigned address
that follows the same OUI structure as a BR/EDR BD_ADDR `[ref:bt-core-5-4]`
Vol 6 Part B §1.3.1. The TxAdd bit in any advertising PDU header is set to 0
when the advertiser uses a public address. Public addresses appear in the AdvA,
TargetA, InitA, and ScanA fields of advertising and connection PDUs.

**Stability.** Permanent. The public address is IEEE-allocated and does not
change across power cycles `[ref:bt-core-5-4]`.

**Linkability.** Identical to BD_ADDR linkability: IEEE OUI lookup maps to
vendor; the address is a permanent tracking handle. A beacon, fitness tracker,
or IoT device using a public LE address presents a permanent globally unique
identifier in every advertising PDU it emits, indefinitely, at its configured
advertising interval.

**Privacy class.** Strong. A permanent, globally unique, OUI-resolvable
address is the strongest possible identifier class.

**Operator control.** Address type selection is a device-level implementation
choice. Devices can be configured to use random addresses instead; however,
many constrained IoT devices and commercial beacons use public addresses
because they predate widespread LE privacy adoption or because the operator
chose simplicity over privacy. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** Public LE addresses are the primary target in
the Becker et al. tracking study; devices using public addresses cannot be
anonymized without a firmware update `[ref:becker2019ble]`. IoT beacons, CGMs,
and asset tags frequently use public addresses because their use case is
intentional identification rather than privacy.

---

### Random Static Address

**Encoding.** A Random Static Address has its top 2 bits set to `11` (binary),
placing it in the "Random Static" category per Core 5.4 Vol 6 Part B §1.3.2.1
`[ref:bt-core-5-4]`. The remaining 46 bits are randomly generated. The TxAdd
bit in advertising PDU headers is set to 1. Random Static addresses are set
at power-on or per-boot and are indistinguishable from a public address in
terms of stability within a session.

**Stability.** Pseudo-static. A Random Static Address changes only when the
device resets or explicitly generates a new address; there is no mandatory
rotation timer. Many devices using Random Static addresses effectively never
change them: the address behaves as a permanent identifier with the appearance
of privacy `[ref:becker2019ble]`.

**Linkability.** An observer tracking a Random Static Address for a device
that never rotates will accumulate the same persistent tracking record as
for a public address. Becker et al. measured that a substantial fraction of
devices using nominally "random" LE addresses in fact used Random Static
addresses that did not rotate across the observation period
`[ref:becker2019ble]`.

**Privacy class.** Linkable. The address appears random but does not carry
the privacy guarantee its name implies unless rotation is actually implemented
and triggered.

**Operator control.** The host can periodically regenerate the Random Static
Address via HCI_LE_Set_Random_Address and re-enable advertising. No mandatory
rotation interval is specified for Random Static addresses in the Core spec;
rotation is purely a host implementation choice `[ref:bt-core-5-4]`. Cross-
reference `04_emission_controls.md`.

**Known leakage incidents.** Becker et al. is the primary citation showing
that Random Static addresses in practice provide substantially weaker privacy
than expected from their name `[ref:becker2019ble]`.

---

### Resolvable Private Address (RPA)

**Encoding.** A Resolvable Private Address (RPA) has its top 2 bits set to
`01` (binary) per Core 5.4 Vol 6 Part B §1.3.2.2 `[ref:bt-core-5-4]`. The
lower 24 bits are a prand (random value) and the upper 22 bits contain a
hash: `hash = ah(IRK, prand)`, where `ah` is an AES-based function and IRK
is the Identity Resolving Key shared with a bonded peer during pairing. A
device that knows the IRK can confirm whether an observed RPA was generated by
the device it bonded with; an observer without the IRK cannot resolve the
address. The LL resolves RPAs against the resolving list via the Privacy
Controller (LL), as defined in Core 5.4 Vol 6 Part B §6 `[ref:bt-core-5-4]`.

**Stability.** Rotating. The Core spec defines a default rotation timeout of
15 minutes at §10.7.2.2 `[ref:bt-core-5-4]`, configurable via
HCI_LE_Set_Resolvable_Private_Address_Timeout. A new prand is generated and
a new hash computed at each rotation, producing a new address that is opaque
to observers without the IRK.

**Linkability.** Despite rotation, RPA-equipped devices are linkable by
adversaries who observe advertising payloads across rotation boundaries.
Becker et al. demonstrated that the combination of advertising payload content
(AD structures that do not change across rotation), inter-event timing, and
scan-response structure can be correlated across rotation events to re-identify
devices with high accuracy `[ref:becker2019ble]`. The attack requires no
cryptographic capability — it is pure traffic analysis based on stable
auxiliary data. Specifically: if the Local Name AD type, TX Power, or
Manufacturer Specific Data payload remains constant across an address rotation,
those stable fields act as a persistent identifier that defeats address rotation.

The IRK itself, if disclosed during pairing (see §le-irk below), allows any
observer who captured the IRK to resolve all past and future RPAs for that
device.

**Privacy class.** Context-dependent. For a device that (a) uses an RPA,
(b) rotates it at or below the 15-minute spec maximum, AND (c) changes all
stable advertising payload fields at each rotation, the RPA provides
meaningful de-anonymization resistance. If any of those conditions are
violated — particularly condition (c) — the RPA does not deliver its intended
privacy guarantee `[ref:becker2019ble]`.

**Operator control.** RPA use requires the Host to enable the LL Privacy
feature (HCI_LE_Set_Address_Resolution_Enable) and configure an IRK in the
resolving list. The rotation timer is configurable; a shorter interval provides
stronger protection at the cost of more frequent address changes that may
confuse bonded peers. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** The primary citation is Becker et al.
`[ref:becker2019ble]`, whose 2019 PETs paper established the methodological
framework for RPA de-anonymization via payload correlation. The paper is the
basis for subsequent work on Apple Find-My privacy analysis
`[ref:heinrich2021openhaystack]` `[ref:heinrich2022airguard]`, in which
Apple's implementation deliberately rotates the RPA every 15 minutes and
encrypts the advertised payload — directly addressing the Becker et al.
threat model.

---

### Random Non-Resolvable Private Address

**Encoding.** A Random Non-Resolvable Private Address has its top 2 bits set
to `00` (binary) per Core 5.4 Vol 6 Part B §1.3.2.3 `[ref:bt-core-5-4]`. The
remaining 46 bits are randomly generated. No IRK is associated; no bonded peer
can resolve it. It provides no long-term identity continuity even to devices
that have previously bonded with the emitter.

**Stability.** Rotating. The spec does not mandate a specific rotation interval
for non-resolvable addresses; they are intended for use cases where the device
does not need ongoing relationships (broadcast-only beacons in privacy-
sensitive contexts).

**Linkability.** An ideally rotating non-resolvable address provides strong
per-rotation unlinkability. However, as with RPA, if other advertising payload
fields (Local Name, service UUIDs, TX Power, Manufacturer Specific Data)
remain constant across rotation events, those fields can be used to cross-
session-link the device `[ref:becker2019ble]`.

**Privacy class.** Strong when actual rotation occurs and all other payload
fields are also changed at each rotation. Absent rotation, it degrades to
pseudo-static linkable.

**Operator control.** Use of non-resolvable private addresses is a host
implementation choice. The host must construct the address and pass it via
HCI_LE_Set_Random_Address. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No specific dedicated incident record; the general
payload-correlation attack of Becker et al. applies `[ref:becker2019ble]`.

---

### Identity Resolving Key (IRK)

**Encoding.** The IRK is a 128-bit key used to generate and resolve RPAs. It
is not transmitted in any advertising PDU, but it is disclosed during the SMP
key distribution phase of LE bonding `[ref:bt-core-5-4]` Vol 3 Part H §3.6.1.
In LE Legacy Pairing, the key distribution occurs after TK-based encryption,
which is vulnerable to brute-force when a six-digit passkey is used (10^6
possible TK values). In LE Secure Connections, the key distribution occurs
after the ECDH exchange and is encrypted with the session key derived from
the LTK, providing substantially stronger protection `[ref:bt-core-5-4]`.

The IRK is carried in the Identity Information SMP PDU (code `0x08`) during
the distribution phase.

**Stability.** Permanent. The IRK is generated once at device initialization
(or on factory reset) and stored in persistent bonding database. It does not
change unless the device is reset or the bonding is cleared.

**Linkability.** Possession of the IRK allows an observer to resolve every RPA
generated by that device — past and future. Any advertising PDU ever recorded
that carries an RPA from this device is retroactively de-anonymized.
Additionally, the IRK distribution during pairing discloses the device's
Identity Address (the public or random static address that the RPA masks),
completing the de-anonymization `[ref:bt-core-5-4]`.

**Privacy class.** Strong. Disclosure of the IRK compromises the entire RPA
privacy scheme for the device permanently.

**Operator control.** IRK disclosure is controlled by the pairing flow: LE
Secure Connections substantially reduces the risk of IRK interception compared
to LE Legacy Pairing. Devices can be configured to not distribute the IRK
during bonding (setting the IdKey bit to 0 in the Key Distribution flags), at
the cost of losing RPA resolvability for bonded peers. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** The BIAS attack by Antonioli et al. targets the
authentication phase of BR/EDR Secure Connections and demonstrates the
broader principle that identity keys, once captured, retroactively compromise
device identity `[ref:antonioli2020bias]`. KNOB reduces the entropy of
negotiated session keys, which weakens the protection of key-distribution
material that occurs after the compromised encryption phase
`[ref:antonioli2019knob]`. For LE Legacy Pairing specifically, an attacker
who captures the pairing exchange can recover the TK via 10^6-value brute
force and thereby recover the IRK in the clear.

---

### LE Connection Access Address

**Encoding.** The 32-bit Access Address (AA) is chosen randomly by the
Initiator and transmitted in cleartext in the CONNECT_IND PDU
`[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1. Once established, it serves as
the physical-channel identifier for the data channel: every LE data PDU on
the connection is preceded by this Access Address in packet framing
(Vol 6 Part B §2.1). The Core spec defines constraints on the AA bit pattern
to prevent it from resembling the fixed advertising-channel AA (0x8E89BED6)
or from having excessive runs of the same bit value.

**Stability.** Per-session. A new AA is generated for each connection
establishment. It is discarded when the connection terminates.

**Linkability.** The AA is a stable per-connection pseudonym. Any observer
who captures the CONNECT_IND and records the AA can track every subsequent
data-channel packet belonging to that connection, even across data-channel
hops, until the connection terminates. The AA combined with the InitA and
AdvA from the CONNECT_IND provides a complete session record.

**Privacy class.** Linkable. The AA is per-session and does not persist across
connections, but within a connection it is a non-rotating stable identifier
visible to any passive observer who captured the CONNECT_IND.

**Operator control.** The AA is generated by the LL automatically; the host
does not control it directly. Its privacy impact is bounded to the duration
of the connection. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** InjectaBLE used knowledge of the AA (combined
with the channel map, hop increment, and connection interval from CONNECT_IND)
to inject malicious traffic into an established BLE connection by predicting
the next connection event channel `[ref:cayre2021injectable]`. The AA's
exposure in CONNECT_IND is a prerequisite for this attack.

---

### TargetA — bonded-peer address disclosure in ADV_DIRECT_IND

**Encoding.** ADV_DIRECT_IND carries two 48-bit addresses: the Advertiser
Address (AdvA) and the Target Address (TargetA) `[ref:bt-core-5-4]`
Vol 6 Part B §2.3.1.2. TargetA is the address of the specific Central the
Peripheral is attempting to reconnect with. Both addresses are cleartext. The
TxAdd/RxAdd bits indicate whether each address is public or random.

**Stability.** Pseudo-static. For bonded devices, TargetA is the stored
address of the Central from the bonding database; it changes only if the
Central re-bonds with a new address.

**Linkability.** ADV_DIRECT_IND exposes a pair assertion: device AdvA has a
persistent bond with device TargetA. Even if both addresses are RPAs, the
observation that these two specific rotating values appear together narrows
the anonymity set significantly. If TargetA is a public address, it directly
identifies the Central device to any observer `[ref:bt-core-5-4]`.

**Privacy class.** Linkable. Discloses a bonded relationship and potentially
the identity of both parties.

**Operator control.** Devices can use undirected advertising (ADV_IND)
instead of ADV_DIRECT_IND, which does not carry TargetA. Extended Advertising
provides additional mechanisms to protect directed advertising (e.g., encrypting
TargetA in an encrypted advertising payload). Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; the disclosure pattern is
a documented property of the protocol `[ref:bt-core-5-4]`.

---

### InitA — Initiator address in CONNECT_IND

**Encoding.** The Initiator Address (InitA) is the 48-bit address of the
Central (Initiator) device, carried in the CONNECT_IND PDU `[ref:bt-core-5-4]`
Vol 6 Part B §2.3.3.1. The InitA field is cleartext. The Central should use
its RPA if one is configured for the peer; otherwise it uses its public or
random static address.

**Stability.** Rotating, if the Central implements RPA for outgoing
connections. Per-connection if a new RPA is generated for each CONNECT_IND.

**Linkability.** If InitA is a public or random static address, it identifies
the Central across all connection attempts. If InitA is an RPA, it is linkable
to the Central only by an observer with the Central's IRK. An observer who
captures multiple CONNECT_IND PDUs from the same Central — recognizable
because the same AdvA appears and the Central is the consistent initiator —
can track the Central's address across connections even if the address rotates.

**Privacy class.** Linkable. Exposure of InitA in CONNECT_IND is an
unavoidable consequence of connection establishment on the advertising channel.

**Operator control.** The Central's host should enable RPA generation for
outgoing connections (HCI_LE_Set_Privacy_Mode). Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; documented in the general
RPA tracking literature `[ref:becker2019ble]`.

---

### ScanA — active-scanner address disclosure in SCAN_REQ

**Encoding.** The Scanner Address (ScanA) is the 48-bit address of the active
scanner, carried in the SCAN_REQ PDU `[ref:bt-core-5-4]` Vol 6 Part B §2.3.2.1.
SCAN_REQ is transmitted on the advertising channel and is observable by any
passive listener on that channel. The SCAN_REQ also carries the AdvA of the
Advertiser being scanned, forming a witnessed proximity pair.

**Stability.** Rotating, if the Scanner implements RPA generation. Per
SCAN_REQ if the host generates a new random address for each scan cycle.

**Linkability.** ScanA directly identifies the scanning device to all passive
observers — not just to the Advertiser being scanned. A scanner using a stable
address reveals its presence, location, and the set of Advertisers it is
interested in. Even with an RPA as ScanA, the set of AdvA values appearing
in SCAN_REQ PDUs from the same rotating address can fingerprint the scanner's
filter list.

**Privacy class.** Linkable. Exposes the scanner's address and its interest
in specific Advertisers to all observers on the advertising channel.

**Operator control.** Active scanning discloses the scanner's address; passive
scanning does not (the scanner does not transmit). Where device discovery does
not require SCAN_RSP data, passive scanning eliminates ScanA exposure.
Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** ScanA exposure is a well-documented privacy issue
with active scanning; it is one of the motivations for passive-scanning mode
and for use of RPA as ScanA in privacy-aware implementations
`[ref:becker2019ble]`.

---

### Local Name — LE advertising

**Encoding.** The Local Name AD types (Complete Local Name `0x09`, Shortened
Local Name `0x08`) carry a UTF-8 device name in LE advertising PDUs
`[ref:bt-core-5-4]` Vol 3 Part C §11.1. The name appears in AdvData within
ADV_IND, ADV_SCAN_IND, SCAN_RSP, and equivalent Extended Advertising payload
fields. In the 31-byte AdvData limit, the name is often shortened in ADV_IND
and provided in full in SCAN_RSP.

**Stability.** Pseudo-static. The same stability characteristics apply as for
the BR/EDR friendly name.

**Linkability.** The Local Name is often the most directly human-readable
identifier in an LE advertising payload. It cross-links to Wi-Fi SSID names
(hotspot SSIDs frequently match the device's Local Name), mDNS hostnames, and
in the case of personally-set names, directly to the owner's identity.
Becker et al. measured the name field as a cross-session linkage signal
`[ref:becker2019ble]`. Because the Local Name does not rotate with the address,
even a device that correctly implements RPA rotation is permanently identifiable
if it continues to include its name in advertising.

**Privacy class.** Context-dependent. A manufacturer-default name (e.g., a
model string) identifies device model class; a user-customized name containing
the owner's identity is a strong identifier.

**Operator control.** The Local Name can be omitted from advertising. The Host
controls AdvData content via HCI_LE_Set_Advertising_Data. The Local Name must
also be changed at each address rotation if RPA privacy is to have practical
effect. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** Becker et al. `[ref:becker2019ble]`. Apple's
response in the context of Find-My accessories is to never include a Local
Name in AirTag advertising payloads and to rotate both the RPA and the
advertising payload content on the same 15-minute timer
`[ref:heinrich2022airguard]`.

---

### Service UUIDs — LE advertising

**Encoding.** LE advertising payloads can include Complete or Incomplete lists
of 16-bit (AD types `0x02`/`0x03`), 32-bit (AD types `0x04`/`0x05`), or
128-bit (AD types `0x06`/`0x07`) service UUIDs per Bluetooth Assigned Numbers
`[ref:bt-assigned-numbers]` and Core 5.4 Vol 3 Part C §11.1. 16-bit UUIDs
are SIG-assigned and map to specific GATT profiles (e.g., 0x180D = Heart Rate
Service, 0x181C = User Data, 0x1810 = Blood Pressure, 0x1808 = Glucose,
0x181A = Environmental Sensing). 128-bit UUIDs are vendor-assigned.

**Stability.** Pseudo-static. The advertised service set reflects the GATT
services the device exposes; it changes only with firmware updates.

**Linkability.** Health-profile service UUIDs are particularly sensitive: a
device advertising 0x1808 (Glucose) in a human-wearable form factor is
consistent with a continuous glucose monitor. The combination of service UUIDs
plus OUI provides a discriminating device-class fingerprint. Service UUIDs
appear in SCAN_RSP and are not rotated with the address, making them persistent
linkage anchors `[ref:bt-assigned-numbers]`.

**Privacy class.** Weak. Service UUIDs identify capability class; combined
with stable address or other payload fields, they become strong identifiers.

**Operator control.** The AdvData payload is host-controlled. Service UUIDs
can be omitted from advertising; the GATT server can still be discovered via
ATT after connection. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory specific to service UUID
leakage; documented as a passive fingerprinting technique in the BLE privacy
literature `[ref:becker2019ble]`.

---

### Manufacturer Specific Data — LE advertising (primary linkability surface)

**Encoding.** Manufacturer Specific Data (AD type `0xFF`) is the most
frequently populated AD type in LE advertising. It begins with a 16-bit
Company Identifier registered in Bluetooth Assigned Numbers
`[ref:bt-assigned-numbers]`, followed by vendor-defined bytes. The Company
Identifier registry has over 3,500 entries as of the 2024 edition
`[ref:bt-assigned-numbers]`. The field appears in ADV_IND AdvData and/or
SCAN_RSP ScanRspData. Its content can include device sub-model identifiers,
firmware version, battery level, state information, and in some implementations,
cryptographically protected identity tokens.

**Stability.** Pseudo-static at the Company Identifier level (permanent);
variable at the payload content level depending on implementation.

**Linkability.** The Company Identifier is a stable vendor label that does
not rotate with the address. Heinrich et al. analyzed Apple's Continuity
protocol payloads — carried in Manufacturer Specific Data with Company ID
0x004C (Apple, Inc.) — and showed the payload fields encode device model,
user account status, and device-state information readable by any passive
observer `[ref:heinrich2021openhaystack]`. The AirGuard project built on
this to detect AirTag presence from the distinctive Manufacturer Specific
Data payload structure `[ref:heinrich2022airguard]`.

Even for vendor payloads that do not carry explicit PII, the Company
Identifier combined with payload length and field structure constitutes a
vendor-specific fingerprint that persists across address rotations.

**Privacy class.** Linkable. The Company Identifier is a permanent, stable
vendor label. Payload content ranges from weak (generic status bits) to
strong (device serial number or per-device cryptographic key material).

**Operator control.** The AdvData payload is host-controlled. Devices can
omit Manufacturer Specific Data, though doing so may break ecosystem features
(e.g., Apple's seamless handoff requires the Continuity payload). Cross-
reference `04_emission_controls.md`.

**Known leakage incidents.** Heinrich et al. `[ref:heinrich2021openhaystack]`
and `[ref:heinrich2022airguard]`. Apple's partial mitigation encrypts certain
Continuity payload fields; the Company ID (0x004C) remains unencrypted by
design.

---

### TX Power Level — chipset and class fingerprint

**Encoding.** The TX Power Level AD type (`0x0A`) carries a single signed
byte representing the transmit power in dBm at which the advertising packet
is transmitted `[ref:bt-core-5-4]` Vol 3 Part C §11.1. This allows a
receiver to compute path-loss between transmitter and receiver as
(TX Power - RSSI), which is used for proximity estimation in ranging profiles.

**Stability.** Pseudo-static. TX Power reflects the device's configured
transmit power level, typically set at firmware initialization.

**Linkability.** TX Power Level is a weak fingerprinting signal on its own —
many devices share the same TX Power value. However, combined with advertising
interval, PDU type, service UUIDs, and payload length, it contributes to a
multi-factor device-class fingerprint. The value does not rotate with the
address and is therefore a persistent component of the advertising fingerprint.

**Privacy class.** Weak. TX Power narrows the device class and contributes
to fingerprinting but does not alone identify a device.

**Operator control.** The host can omit the TX Power Level AD type from
AdvData. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; documented as a component
of passive BLE fingerprinting `[ref:becker2019ble]`.

---

### Channel Map — locale fingerprint in CONNECT_IND

**Encoding.** The Channel Map (ChM) field in CONNECT_IND is a 37-bit bitmask
identifying which of the 37 LE data channels are marked as "used" by the
Initiator for the connection `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1.
Channels overlapping with Wi-Fi or other ISM interference are marked unused.

**Stability.** Per-session. A new Channel Map is established at each
connection. The pattern of consistently unused channels is characteristic of
the RF environment at the connection site — a locale fingerprint rather than
a device fingerprint.

**Linkability.** A device that consistently connects in the same RF environment
will produce a consistent Channel Map pattern across connection events. Cross-
correlating the Channel Map with known Wi-Fi channel occupancy at a site
enables approximate geolocation of connection events. The Channel Map also
contributes to hop-sequence prediction necessary for traffic following, as
demonstrated in the InjectaBLE attack context `[ref:cayre2021injectable]`.

**Privacy class.** Weak. The Channel Map is per-session and environment-
dependent; it is an environmental fingerprint rather than a device identifier.

**Operator control.** The host can submit an updated Channel Map via
HCI_LE_Set_Host_Channel_Classification. No operator control eliminates the
disclosure of used-channel patterns in CONNECT_IND. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** InjectaBLE used the Channel Map from CONNECT_IND
to precisely predict data-channel scheduling `[ref:cayre2021injectable]`.

---

### Connection Parameters — device-class fingerprint in CONNECT_IND

**Encoding.** CONNECT_IND carries the full connection parameter set:
Connection Interval (Interval field, in 1.25 ms units), Peripheral Latency
(Latency, in connection events), Supervision Timeout (Timeout, in 10 ms
units), Hop Increment (5-bit field, values 5–16), and Sleep Clock Accuracy
(SCA, 3-bit class, 0–7) `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1.

**Stability.** Per-session in the strict sense; however, the same Central
implementation consistently chooses similar or identical parameters when
connecting to the same class of Peripheral.

**Linkability.** The combination of (Interval, Latency, Timeout, Hop, SCA) is
a fingerprint of the Central implementation. Smartphones from the same vendor
and OS version consistently choose identical or near-identical parameters. An
observer who captures CONNECT_IND PDUs can infer the Central's OS, platform,
and in some cases OS version from these parameters.

**Privacy class.** Weak. Connection parameters fingerprint the Central
implementation family, not a specific device instance.

**Operator control.** The Central chooses connection parameters; no operator
control can prevent the Central from disclosing its preferred parameters in
CONNECT_IND. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; documented as part of BLE
device fingerprinting research `[ref:becker2019ble]`.

---

### LE Feature Set — chipset capability fingerprint

**Encoding.** The LE feature bitmask is exchanged in the LL_FEATURE_REQ and
LL_FEATURE_RSP LL Control PDUs (opcodes 0x09 and 0x0A) `[ref:bt-core-5-4]`
Vol 6 Part B §2.4.2. The bitmask is 8 bytes wide; each bit indicates support
for a specific LE Link Layer feature. Key bits include: LE Encryption (bit 0),
Connection Parameters Request (bit 1), LL Privacy (bit 6), LE Data Packet
Length Extension (bit 5), LE 2M PHY (bit 8), LE Coded PHY (bit 11), Extended
Advertising (bit 12), Periodic Advertising (bit 13), Channel Selection
Algorithm #2 (bit 14), and LE Isochronous Channels (bit 32)
`[ref:bt-core-5-4]`.

**Stability.** Permanent. The LL feature set reflects the controller chipset's
hardware capabilities and firmware implementation; it changes only with
firmware updates.

**Linkability.** The LL feature bitmask is a strong chipset fingerprint.
Different controller chipsets support different LE feature sets; the specific
combination of supported and unsupported features identifies the chipset
family and often the firmware version. This is exchanged during connection
setup and is visible to any observer who can follow data-channel PDUs.
Combined with the LMP version (for dual-mode devices), the LL feature bitmask
can identify a specific controller chipset with high precision.

**Privacy class.** Weak. The feature set identifies chipset family, not a
specific device instance, but it is a persistent and non-rotating identifier.

**Operator control.** The feature bitmask is determined by controller firmware
and is not modifiable by the operator via HCI. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** BrakTooth version identification for attack
targeting exploited the fact that the LL Version indicator and feature set
together fingerprint the vulnerable controller versions
`[ref:garbelini2021braktooth]`. This entry addresses the §02 TODO #4 (LL
feature bitmask table deferred to §03).

---

### LLID and NESN/SN — traffic-pattern fingerprint

**Encoding.** Every LE data PDU header carries a 2-bit LLID (Link Layer ID)
field, a 1-bit NESN (Next Expected Sequence Number), and a 1-bit SN (Sequence
Number) `[ref:bt-core-5-4]` Vol 6 Part B §2.4.1. LLID = 01 indicates an LL
Control PDU; LLID = 10 or 11 indicates an L2CAP fragment. NESN and SN
implement alternating-bit ARQ. These fields appear in cleartext even when
the data channel is encrypted.

**Stability.** Per-frame. The LLID changes with each PDU type; NESN/SN toggle
per PDU.

**Linkability.** The sequence of LLID values across a connection reveals the
structure of the data exchange: LL Control PDUs (LLID=01) correspond to
parameter negotiation or feature exchanges; L2CAP PDUs (LLID=10/11) reveal
data transfer activity. The timing and length patterns of data PDUs contribute
to traffic-analysis attacks even when the content is encrypted — analogous to
the cross-layer privacy problem framed in the IETF context by
`[ref:rfc7844]`.

**Privacy class.** Weak. LLID patterns reveal protocol-layer activity but not
content; they are a contributing signal for traffic analysis rather than a
direct identifier.

**Operator control.** No operator control over LLID/NESN/SN; these are
mandatory header fields not suppressible by encryption of the payload.
Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** InjectaBLE exploited the predictable NESN/SN
alternating pattern to correctly sequence injected packets
`[ref:cayre2021injectable]`.

---

### Advertising Set ID — ADI SID in extended advertising

**Encoding.** The Extended Advertising Header's AdvDataInfo (ADI) field
carries a 4-bit Set ID (SID) and a 12-bit Data ID (DID) `[ref:bt-core-5-4]`
Vol 6 Part B §2.3.4.9. The SID is assigned by the Host when creating an
advertising set (HCI_LE_Set_Extended_Advertising_Parameters); it identifies
which advertising set the PDU belongs to. The DID changes when the advertising
data changes, allowing Scanners to skip unchanged data. Both appear in
ADV_EXT_IND on the primary advertising channels and in AUX_ADV_IND on
secondary channels.

**Stability.** Pseudo-static. The SID is stable for the lifetime of the
advertising set; it changes only when the advertising set is reconfigured.

**Linkability.** The SID combined with AdvA enables per-set tracking across
channel transitions. A device advertising multiple sets discloses how many
concurrent advertising sets it maintains, which is a device-capability
fingerprint. The DID changing when AdvData changes leaks update timing
information to passive observers.

**Privacy class.** Linkable. The SID is a stable per-advertising-set identifier
that does not rotate independently of the AdvA.

**Operator control.** The SID is assigned by the host; its use is mandatory
when Extended Advertising is used. Minimizing the number of distinct advertising
sets reduces the fingerprinting surface. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; documented as a property
of Extended Advertising `[ref:bt-core-5-4]`.

---

### CTEInfo — direction-finding antenna pattern fingerprint

**Encoding.** The CTEInfo field (1 byte) in the Extended Advertising Header
is present when the Constant Tone Extension (CTE) is appended to the PDU
`[ref:bt-core-5-4]` Vol 6 Part B §2.3.4.9. It encodes CTE type (AoA = 0,
AoD with 1 µs slots = 1, AoD with 2 µs slots = 2) and CTE length
(in 8 µs units, values 2–20, representing 16–160 µs of CTE). The CTE
itself is a constant carrier tone appended after the PDU CRC, used for
Angle of Arrival (AoA) or Angle of Departure (AoD) measurements.

**Stability.** Pseudo-static. CTEInfo reflects the device's configured CTE
parameters, set by the host and not changed dynamically for a given
advertising set.

**Linkability.** CTEInfo exposes the device's direction-finding capability
and configuration. The combination of CTE type and length is a fingerprint
of the device's antenna array hardware. Devices using AoA (CTE type 0) emit
a constant tone for the receiver to measure; this enables precise direction-
finding by any receiver with an antenna array, providing the passive observer
with a bearing to the emitter `[ref:bt-core-5-4]`.

**Privacy class.** Weak. CTEInfo identifies the device's CTE configuration
and antenna class but does not alone identify a specific device.

**Operator control.** CTE transmission is enabled by the host via
HCI_LE_Set_Connectionless_CTE_Transmit_Enable. Disabling CTE transmission
removes this identifier and the associated direction-finding exposure.
Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory. The privacy implications
of CTE-enabled direction finding — that any CTE-equipped receiver can
precisely locate an emitting device — are an acknowledged design trade-off
for the AoA/AoD positioning use case `[ref:bt-core-5-4]`.

---

## LE Audio identifiers

### BIS_ID — BIS index in a BIG

**Encoding.** Within a Broadcast Isochronous Group (BIG), each Broadcast
Isochronous Stream (BIS) is identified by a 1-byte BIS index in the range
1–31 `[ref:bt-core-5-4]` Vol 6 Part B §2.7. The BIS index appears in BIS
Data PDU headers and in the BIG Create parameters announced in AUX_SYNC_IND.

**Stability.** Per-session. BIS indices are assigned when the BIG is created
and discarded when it terminates.

**Linkability.** The BIS index combined with the BIG's Access Address (also
announced in AUX_SYNC_IND) identifies a specific audio stream within the
group. An observer who captures AUX_SYNC_IND can enumerate all BIS streams
in the BIG.

**Privacy class.** Weak. BIS index identifies a stream within a BIG; the
BIG itself is identified by the Broadcaster's AdvA and the Broadcast_ID.

**Operator control.** BIS indices are assigned by the Broadcaster host.
No operator control eliminates their disclosure; the indices must be announced
for Synchronizers to tune. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** None specific; this is a structural property of
the LE Audio BIS architecture `[ref:bt-core-5-4]`.

---

### Broadcast_ID — 24-bit Auracast broadcast identifier

**Encoding.** The Broadcast_ID is a 24-bit value included in the Broadcast
Audio Announcement service data in AUX_ADV_IND or LE Audio-specific
advertising structures `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2. It identifies
a specific Auracast broadcast source and persists as long as the source is
active. The Broadcast_ID is publicly broadcast so that Synchronizers can
discover and identify the stream.

**Stability.** Pseudo-static. The Broadcast_ID remains constant for the
lifetime of a broadcast session and is generated fresh each time the source
starts a new broadcast.

**Linkability.** The Broadcast_ID combined with the source's AdvA enables
tracking of a specific Auracast source. For public Auracast broadcasts, the
Broadcast_ID is intentionally stable so that receivers can re-synchronize
after a brief disconnection.

**Privacy class.** Weak. The Broadcast_ID identifies the stream but not the
device owner; it is intended for public use.

**Operator control.** The Broadcast_ID is set by the Broadcaster host.
For privacy-sensitive deployments, regenerating the Broadcast_ID at each
session prevents long-term tracking. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** None specific. The public nature of Auracast
broadcasts is intentional; the Broadcast_ID's privacy implications are a
design trade-off for discoverability `[ref:bt-core-5-4]`.

---

### Broadcast_Code — encryption key for encrypted BIS streams

**Encoding.** The Broadcast_Code is a 16-byte (128-bit) pre-shared key used
to encrypt BIS streams within a BIG `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2.
It is not transmitted over the air; it must be distributed out-of-band (e.g.,
via QR code, NFC tap, or application-layer channel). An observer without the
Broadcast_Code cannot decrypt the BIS audio content.

**Stability.** Permanent within a deployment context. The Broadcast_Code is
configured by the operator and does not change unless explicitly rotated.

**Linkability.** Possession of the Broadcast_Code enables decryption of all
past and future encrypted BIS traffic. If the Broadcast_Code is stored in an
application or distributed via an insecure channel, it constitutes a long-lived
decryption credential for all broadcast audio on that BIG.

**Privacy class.** Strong. The Broadcast_Code is the primary access control
for encrypted LE Audio broadcasts; its compromise enables bulk passive
decryption.

**Operator control.** The Broadcast_Code is entirely operator-controlled.
Key rotation, secure distribution, and revocation are operator responsibilities.
The Core spec provides no key-management infrastructure for Broadcast_Code;
out-of-band mechanisms must supply this `[ref:bt-core-5-4]`. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** No published incident; the Broadcast_Code security
model depends entirely on out-of-band distribution security, which is outside
the scope of the Core specification `[ref:bt-core-5-4]`.

---

### CIS_ID and CIG_ID — connected isochronous stream identifiers

**Encoding.** Connected Isochronous Streams are organized into Connected
Isochronous Groups (CIGs). Each CIG has a 1-byte CIG_ID and each CIS within
a CIG has a 1-byte CIS_ID `[ref:bt-core-5-4]` Vol 6 Part B §2.6. These
identifiers appear in the LL_CIS_REQ LL Control PDU (opcode 0x1C) exchanged
during CIS establishment and in CIS Data PDU headers.

**Stability.** Per-session. CIG_ID and CIS_ID are assigned when the CIG/CIS
is created and discarded when torn down.

**Linkability.** CIG_ID and CIS_ID together identify a specific audio stream
pair within an established connection. They are visible to any observer who
can follow the data-channel PDUs. The number of simultaneously active CISes
in a CIG is a device-capability fingerprint.

**Privacy class.** Weak. Per-session identifiers with limited cross-session
linkage potential.

**Operator control.** CIG_ID and CIS_ID are assigned by the host. No operator
control eliminates their disclosure in the LL negotiation PDUs. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** None specific `[ref:bt-core-5-4]`.

---

## Mesh identifiers

### Mesh Unicast Address

**Encoding.** Each provisioned Bluetooth Mesh node is assigned a 15-bit
Unicast Address (values 0x0001–0x7FFF) during provisioning `[ref:bt-core-5-4]`
Vol 3 Part S §3.4.2. Unicast Addresses appear in the Destination Address
and Source Address fields of every Mesh network PDU. Mesh PDUs are carried
over LE advertising (ADV_NONCONN_IND) or GATT (for proxy nodes).

**Stability.** Permanent within a network deployment. The Unicast Address is
assigned during provisioning and does not change unless the node is
reprovisioned.

**Linkability.** The Unicast Address is a stable network-layer identifier for
a specific mesh node. A passive observer who captures mesh advertising PDUs
can build a map of all Unicast Addresses in the network. The Unicast Address
appears in the cleartext Network PDU header `[ref:bt-core-5-4]`.

**Privacy class.** Linkable. The Unicast Address is a stable, network-layer
device identifier visible in every mesh PDU.

**Operator control.** Unicast Address assignment is an operator function as
part of mesh provisioning. Re-provisioning a node changes its Unicast Address
but is operationally disruptive. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated CVE; the Unicast Address's presence
in cleartext network PDU headers is a design characteristic of Bluetooth Mesh
documented in the specification `[ref:bt-core-5-4]`.

---

### Mesh Network ID and NID

**Encoding.** The Network ID is an 8-byte (64-bit) public value derived from
the Network Key (NetKey) of a mesh network subnet `[ref:bt-core-5-4]`
Vol 3 Part S §3.8.6. The NID is a 7-bit compressed form of the Network ID
that appears in every mesh Network PDU header. An observer who captures
multiple NID values can identify all PDUs belonging to the same subnet,
even without the NetKey.

**Stability.** Pseudo-static. The NID and Network ID change only when the
NetKey is updated via the Key Refresh Procedure, which is operationally
complex.

**Linkability.** The NID enables grouping of all mesh PDUs from the same
subnet, allowing an observer to map network topology and message traffic
patterns without decrypting PDU payloads. If the same Network ID appears in
multiple physical locations, it indicates the same mesh network spans those
locations.

**Privacy class.** Linkable. The NID uniquely identifies the subnet to any
observer; combined with Unicast Addresses in the PDU, it maps the full mesh
node set.

**Operator control.** The Network ID and NID are derived from the NetKey.
Key Refresh changes the NID but is operationally expensive. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory; the NID exposure is a
documented property of the Bluetooth Mesh specification `[ref:bt-core-5-4]`.

---

### Mesh IV Index — deployment age indicator

**Encoding.** The IV Index is a 32-bit replay-prevention counter used in mesh
PDU authentication `[ref:bt-core-5-4]` Vol 3 Part S §3.8.4. The IV Index is
not transmitted in cleartext in the Network PDU header, but the IV Update flag
is advertised in Mesh Beacon Service Data and in Secure Network Beacon PDUs,
both of which are observable over the air. The current IV Index can be inferred
from the IV Update state and beacon content.

**Stability.** Pseudo-static, increasing. The IV Index increments at most once
per 96 hours (the minimum IV Update interval) and must increment at least once
per 96 weeks (mandatory maximum interval before the sequence number space is
exhausted) `[ref:bt-core-5-4]`.

**Linkability.** The IV Index value indicates the operational age of the mesh
network. A high IV Index provides an approximate lower bound on the network's
deployment lifetime.

**Privacy class.** Weak. The IV Index is a deployment-age indicator, not a
device identifier; its information content is limited.

**Operator control.** IV Index advancement is managed by the mesh network
provisioner and designated IV Update initiators. The IV Update beacon cannot
be suppressed. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** No dedicated advisory `[ref:bt-core-5-4]`.

---

## Host-side identifiers (HCI)

### HCI_Read_Local_Version_Information — vendor fingerprint

**Encoding.** The HCI_Read_Local_Version_Information command (OGF=0x04,
OCF=0x0001) `[ref:bt-core-5-4]` Vol 2 Part E §7.4.1 returns: HCI Version
(1 byte, Core spec version), HCI Revision (2 bytes, manufacturer-specific
revision), LMP Version (1 byte), Manufacturer Name (2 bytes, Company Identifier
from Bluetooth Assigned Numbers `[ref:bt-assigned-numbers]`), and LMP
Subversion (2 bytes, manufacturer-specific firmware build). This crosses the
HCI transport (USB/UART/SDIO) between host and controller. It is visible to
any process with HCI-level access (kernel modules, USB sniffers, privileged
applications using raw HCI sockets).

**Stability.** Permanent at the Manufacturer Name and LMP Version level;
pseudo-static at the LMP Subversion level (changes with firmware updates).

**Linkability.** The Company Identifier maps to a controller manufacturer.
The LMP Subversion identifies the specific firmware build, which can be
correlated with known vulnerability records for that build version. Combined
with the OTA LL_VERSION_IND (opcode 0x0F) which carries the same Company ID
and subversion `[ref:bt-core-5-4]` Vol 6 Part B §2.4.2, both a local HCI
observer and a remote data-channel observer can independently confirm the
controller identity.

**Privacy class.** Linkable. The manufacturer and version information is a
persistent controller fingerprint visible to any entity with HCI access.

**Operator control.** No operator control can prevent the
HCI_Read_Local_Version_Information response from being generated; the
controller must respond per the Core spec. OS-level access control
(restricting which processes can open raw HCI sockets) limits the exposure
to the host. Cross-reference `04_emission_controls.md`.

**Known leakage incidents.** BrakTooth's attack campaign required knowledge
of the target's LMP version and subversion to select the appropriate fuzzing
payload `[ref:garbelini2021braktooth]`. The equivalent LL_VERSION_IND OTA
disclosure enables remote controller fingerprinting within a connection.

---

### Vendor-Specific HCI Events — OS and chipset fingerprint

**Encoding.** Vendor-Specific HCI events use Event Code 0xFF `[ref:bt-core-5-4]`
Vol 2 Part E §5.4.4. The subsequent payload is entirely manufacturer-defined.
Their presence, frequency, and subevent code values fingerprint the controller
manufacturer, as each vendor defines a distinct set of proprietary events for
power management, extended diagnostics, antenna switching, and firmware updates.

**Stability.** Permanent at the subevent code structure level; the specific
events emitted in a given session depend on the host's use of vendor-specific
HCI commands.

**Linkability.** The pattern of vendor-specific events is a strong controller
family fingerprint. An HCI sniffer can identify the controller manufacturer
from the subevent codes without any OUI lookup. Combined with
HCI_Read_Local_Version_Information, the event pattern confirms the chipset
identity.

**Privacy class.** Weak. Vendor-specific events identify chipset family and
operating context; they do not alone identify a specific device instance.

**Operator control.** Vendor-specific events are generated by the controller
in response to host commands or internal state changes. The host can reduce
their frequency by avoiding vendor-specific HCI commands, but some baseline
set may be emitted unconditionally by the controller firmware. Cross-reference
`04_emission_controls.md`.

**Known leakage incidents.** BlueBorne exploited parsing vulnerabilities in
the BlueZ kernel HCI handling layer; several affected code paths were triggered
by malformed vendor-specific event processing `[ref:seri2017blueborne]`.

---

## Cross-protocol linkages

This subsection calls out identifier linkages that span Bluetooth and other
wireless protocols co-located on the same device. These are not enumerated as
standalone identifier entries because the linkage is a structural property of
multi-radio chipsets rather than a Bluetooth-specific protocol behavior.

### BD_ADDR and Wi-Fi MAC on the same chipset

Many dual-radio consumer chipsets (Wi-Fi + Bluetooth, or Wi-Fi + BLE) appear
to assign addresses from the same IEEE OUI block with the lower address
bytes differing by a fixed, small offset — commonly 1, 2, or 3. An observer
who recovers the Bluetooth BD_ADDR of a device and independently observes
its Wi-Fi MAC address (from an 802.11 beacon or probe frame) can in principle
confirm the two addresses belong to the same physical device by testing
small offsets within the same OUI.

This is a widely reported implementation characteristic of chipsets from
major silicon vendors. A peer-reviewed primary source quantifying the
offset distribution across chipset families is not currently in this
monograph's BibTeX file. The claim is therefore scoped as an open research
question — see §09 OQ-09 — rather than asserted as established fact in
this section. A field-measurement study would close the gap and is the
research path most likely to advance regulatory framing of cross-protocol
identifier-rotation discipline.

The cross-protocol nature of this kind of linkage is the analogous concern
addressed by `[ref:rfc7844]` for DHCP (Wi-Fi + DHCP MAC linkage); the
RFC 7844 framing models how cross-protocol identifier correlation defeats
per-protocol privacy measures, even though that RFC does not directly
address the Bluetooth case.

### BD_ADDR LAP and inquiry-derived discoverability fingerprint

A Bluetooth device that is discoverable (inquiry-scan enabled) exposes its LAP
in the Access Code Sync Word, its UAP via HEC brute-force, and its full BD_ADDR
in the FHS response. The combination of all three observations produces the
full BD_ADDR from entirely passive means, without any active probing that would
be logged by the target device. The sequence is documented in the Core spec's
description of the inquiry procedure `[ref:bt-core-5-4]` Vol 2 Part B §6.3.

---

## §02 inconsistencies noted during §03 authoring

The following issues in §02 are noted for the user's review. §02 has not been
modified; these are flagged for a future §02 revision pass.

1. **§02 TODO #4 (LL_FEATURE_REQ / RSP bitmask table):** The §02 TODO deferred
   the feature bitmask enumeration to §03. This section provides the conceptual
   catalog (section §le-feature-set) but does not provide a full machine-
   readable bitmask table. The §02 TODO should be updated to reference §03's
   coverage and note whether an appendix table is needed.

2. **§02 CTEInfo Extended Header Flags errata TODO:** The §02 TODO for
   verifying the Extended Header Flags byte ordering against Core 5.4 errata
   remains open and must be resolved before §02 is accepted. §03 references
   CTEInfo citing Vol 6 Part B §2.3.4.9; if the errata changes the field
   layout, the §03 description of CTEInfo bit positions may need revision.

3. **§02 LL_ENC_REQ / RSP byte layout TODO:** The §02 TODO for the LL_ENC_REQ
   / LL_ENC_RSP CtrData fields is not covered in §03 because those fields
   interact with the KNOB attack (§05) rather than constituting identifier
   leakage per se. The §02 forward reference to §05 is appropriate.

4. **LT_ADDR clarity in §02 Packet Header section:** §02 describes LT_ADDR as
   a "per-device" identifier within the piconet but does not note that it is
   reassigned at reconnection. §03's omission of LT_ADDR as a standalone
   identifier entry is intentional — LT_ADDR has no persistent linkage value
   across reconnections — but the §02 description could be clearer on this
   point to avoid reader confusion.
