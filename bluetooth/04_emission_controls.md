# 4. Emission controls

The operator-side knobs the Bluetooth stack provides for limiting what
gets transmitted, when, and for how long. The privacy and EW posture of a
deployed device is the product of these controls. This section catalogs
every control referenced from [`identifiers.yaml`](identifiers.yaml) and
assesses its real-world effectiveness using three distinct numbers: the
spec-mandated default, the real-world shipped default as observed in
published research, and the operator-accessible API available in practice.

The three-number framing is the EW contribution of this section: even when
a privacy control exists in the Core 5.4 specification, the operator's
effective-control posture depends entirely on what their OS, chipset, and
firmware vendor expose at the API layer. A control that exists only at the
HCI level without a corresponding OS API is, from the operator's
perspective, not accessible.

---

## Control index

| Control ID | Layer | Spec default | Real-world default | Effectiveness |
|---|---|---|---|---|
| `discoverable-mode-control` | BR/EDR Baseband | General discoverable | General discoverable (most headsets/speakers remain on) | Partial |
| `non-discoverable-mode` | BR/EDR Baseband | — (off unless set) | Inconsistently applied | Partial |
| `hci-write-local-name` | BR/EDR Host | Device name set by manufacturer | Factory-set string shipped as default | Nominal |
| `hci-write-cod` | BR/EDR Host | Device class at manufacture | Accurate class shipped | Partial |
| `hci-write-extended-inquiry-response` | BR/EDR Host | Optional; populated when supported | Populated with name, services, Mfr data | Nominal |
| `connection-required` | BR/EDR / LE LL | Values exposed in-connection only | Requires active connection | Partial |
| `advertising-disable` | LE LL | Advertising enabled when peripheral | Advertising enabled by default | Nominal |
| `le-address-type-selection` | LE LL | Public address | Public or random-static (chipset-dependent) | Partial |
| `hci-set-random-address` | LE LL | No mandatory rotation schedule | Rotation at reset / reboot only | Nominal |
| `le-rpa-enable` | LE LL | Disabled (opt-in) | Enabled on modern iOS/Android; inconsistent elsewhere | Partial |
| `hci-set-rpa-timeout` | LE LL | 900 s (15 min) | 900 s in most stacks | Nominal |
| `ll-privacy-mode` | LE LL | Network Privacy mode | Network Privacy where RPA is enabled | Partial |
| `payload-rotation-discipline` | LE Host | No spec mandate | Payloads rarely rotated with address | Nominal |
| `hci-set-advertising-data` | LE Host | No content restriction | Name, services, Mfr data included by default | Nominal |
| `name-omission-policy` | LE Host | No spec mandate | Name included by default | Nominal |
| `service-uuid-omission-policy` | LE Host | No spec mandate | UUIDs included by default | Nominal |
| `manufacturer-data-omission-policy` | LE Host | No spec mandate | Mfr data included by default | Nominal |
| `tx-power-omission-policy` | LE Host | Optional; omit or include | Often included | Nominal |
| `adv-type-selection` | LE LL | ADV_IND (connectable) for peripherals | ADV_IND default; directed rarely used | Partial |
| `passive-scan-mode` | LE LL | Active scan (SCAN_REQ) | Active scan common on mobile OSs | Nominal |
| `ext-adv-set-minimization` | LE LL (5.0+) | No restriction on number of sets | Multiple sets used for parallel roles | Nominal |
| `le-secure-connections-pairing` | SMP | Negotiated; SC supported if both support | SC enabled on modern OSs | Partial |
| `irk-distribution-flag` | SMP | Distributed by default during bonding | Distributed when RPA/privacy is enabled | Partial |
| `connection-lifetime-control` | LE LL | No mandatory reconnect | Connection-dependent identifiers per session | Partial |
| `connection-parameter-negotiation` | LE LL | Negotiated by Central | Determined by Central's policy | Partial |
| `hci-le-set-host-channel-classification` | LE LL | All 37 channels available | All channels typically enabled | Nominal |
| `hci-le-set-connectionless-cte-transmit-enable` | LE LL | Disabled (opt-in) | Rarely deployed outside specialized hardware | Partial |
| `le-audio-bis-controls` | LE Audio LL | BIS enabled when broadcaster active | Broadcast enabled on Auracast devices | Nominal |
| `broadcast-code-out-of-band-distribution` | LE Audio | No encryption by default | Open Auracast typically unencrypted | Nominal |
| `broadcast-code-rotation-policy` | LE Audio Host | No rotation mandate | Rotation policy undefined in most deployments | Nominal |
| `broadcast-id-session-refresh` | LE Audio LL | Stable per session | Session-lifetime stable | Nominal |
| `mesh-key-refresh` | Mesh | Key Refresh Procedure defined | Rarely executed in practice | Nominal |
| `mesh-iv-update-control` | Mesh | IV Update once per 96 weeks mandatory | Minimum-rate execution typical | Nominal |
| `mesh-reprovisioning` | Mesh | Provisioner-controlled | High operational cost; infrequent | Nominal |
| `hci-access-control` | HCI | No access control by spec | OS-managed capability model | Partial |
| `vendor-hci-command-restriction` | HCI | No restriction by spec | No restriction in most desktop OSs | Nominal |

---

## BR/EDR controls

### discoverable-mode-control — inquiry scan enable/disable

**What it controls.** Whether a BR/EDR device responds to `INQUIRY`
packets. A device in General Discoverable mode listens on 32 dedicated
inquiry-scan frequencies and responds with FHS packets — disclosing
BD_ADDR, Class of Device, clock offset, and the EIR-supported flag in
one unauthenticated exchange. A device in Limited Discoverable mode does
the same for 30.72 seconds after a user action, then goes non-discoverable
`[ref:bt-core-5-4]` Vol 3 Part C §4.1. A non-discoverable device does not
respond to inquiries at all, though it still responds to page attempts if
its BD_ADDR is already known to the initiator.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.18
(`HCI_Write_Scan_Enable`); Vol 3 Part C §4.1 (GAP discoverable modes).

**Default per spec.** The Core specification does not mandate a power-on
default for discoverability. GAP requires that the device document its
supported modes `[ref:bt-core-5-4]` Vol 3 Part C §4.1.1.

**Real-world default.** Consumer electronics (Bluetooth headsets, speakers,
keyboards) commonly ship with General Discoverable mode active after each
power-on and maintain it indefinitely once a pairing has been completed.
This behavior is convenient for re-pairing but means the device's BD_ADDR,
Class of Device, and friendly name are continuously observable to any
nearby scanner. <TODO: locate a peer-reviewed or CVE-anchored
population-level measurement of the fraction of BR/EDR devices that
remain in General Discoverable mode indefinitely; current claim is based
on widespread practitioner consensus but lacks a citable primary source.>

**Operator-accessible API.** `HCI_Write_Scan_Enable` (OGF 0x03,
OCF 0x001A) takes an 8-bit parameter: `0x00` = no scans,
`0x01` = inquiry scan only (discoverable, not connectable),
`0x02` = page scan only (connectable, not discoverable), `0x03` = both
`[ref:bt-core-5-4]` Vol 2 Part E §7.3.18. Host OS APIs: BlueZ exposes
this via `hciconfig hci0 noscan / iscan / pscan / piscan`; on macOS the
Bluetooth preference pane ("Discoverable") maps to this command; on
Windows the Bluetooth control panel sets discoverability. Programmatic
access requires elevated privilege on all major platforms.

**Effectiveness against passive listeners.** Partial. Disabling
discoverability prevents FHS packet emission (removing BD_ADDR, CoD, and
clock-offset disclosure) and EIR emission. However, if the device is
connectable (page scan on), the DAC-based page frequency sequence derived
from the BD_ADDR is still observable to an attacker who already knows the
target BD_ADDR.

**Effectiveness against active attackers.** Partial. A non-discoverable
device cannot be found by an attacker who does not already know its
BD_ADDR. Against an attacker who has previously observed the BD_ADDR
(e.g., from a prior FHS capture), non-discoverable mode only prevents
the inquiry response; a directed page can still complete.

**Failure modes.** Many mobile OSs and media-player applications cycle
discoverability back on automatically when a Bluetooth pairing UI is
opened, without user awareness that this changes the radio-observable
state. Headsets with multi-point pairing commonly re-enter General
Discoverable mode on every power cycle. <TODO: cite a specific documented
case of automatic re-discoverability from a major platform vendor's security
advisory or research paper.>

**Related identifiers.** `bd-addr`, `lap`, `nap`, `class-of-device`,
`bd-friendly-name`, `eir-service-uuids`, `eir-manufacturer-data`,
`clock-offset`.

---

### non-discoverable-mode — BR/EDR inquiry scan suppression

**What it controls.** The non-discoverable state (`HCI_Write_Scan_Enable`
with inquiry scan disabled) is listed separately in `identifiers.yaml`
because it is referenced as an emission control on identifiers where the
distinction between "discoverable suppressed" and "fully silent" matters.
Functionally, it is the same HCI mechanism as `discoverable-mode-control`
with the inquiry-scan bit cleared.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.18; Vol 3 Part C §4.1.

**Default per spec.** No spec-mandated default; depends on GAP role.

**Real-world default.** Same as `discoverable-mode-control` above: many
consumer devices remain discoverable indefinitely post-pairing.

**Operator-accessible API.** Identical to `discoverable-mode-control`:
`HCI_Write_Scan_Enable`. Setting page scan only (`0x02`) achieves non-
discoverable but connectable; setting no scans (`0x00`) achieves both
non-discoverable and non-connectable (silent).

**Effectiveness against passive listeners.** Strong for inquiry-response
frames (FHS is not emitted). Ineffective against a listener who already
holds the BD_ADDR and can follow page-scan frequencies.

**Effectiveness against active attackers.** Partial — same caveats as
`discoverable-mode-control`.

**Failure modes.** As above; also, some SDP and RFCOMM profile
implementations re-enable inquiry scan when a profile-specific service is
started, overriding the user's non-discoverable preference without
notification.

**Related identifiers.** `bd-addr`, `lap`, `nap`, `bd-friendly-name`,
`clock-offset`.

---

### hci-write-local-name — BR/EDR friendly name control

**What it controls.** The Bluetooth Local Name carried in the EIR
(Extended Inquiry Response) and returned by `Remote_Name_Request`. This is
the human-visible string shown in device pairing UIs: the source of
employee name, asset identifier, or organizational name leakage in the
BR/EDR advertising surface `[ref:bt-core-5-4]` Vol 3 Part C §8.3.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.11
(`HCI_Write_Local_Name`). The Local Name is a UTF-8 string of up to
248 bytes `[ref:bt-core-5-4]` Vol 3 Part C §8.3.

**Default per spec.** The spec does not mandate a default value; the name
is set at manufacture or by the host. A zero-length name is permitted
`[ref:bt-core-5-4]` Vol 3 Part C §8.3.

**Real-world default.** Most consumer Bluetooth devices ship with a name
that encodes both the manufacturer and a user-personalizable field (e.g.,
`[FirstName]'s AirPods`, `JABRA-Evolve2-85`, `Generic Headset`). Smartphone
pairings commonly inherit the device's OS-level username or device name.
This is the primary source of personnel name leakage in BR/EDR environments
`[ref:becker2019ble]`. Becker et al. (2019) found that device names were
among the most discriminating stable identifiers surviving address rotation
in their corpus, consistent with names being rarely changed post-setup.

**Operator-accessible API.** `HCI_Write_Local_Name` (OGF 0x03, OCF 0x0013).
On macOS: System Settings → General → About → Device Name (propagates to
Bluetooth). On iOS: Settings → General → About → Name. On Android: Settings
→ About Phone → Device Name. On Linux: BlueZ `bluetoothctl system-alias
<name>`. All major platforms expose a user-accessible rename function but
none prompt users to consider the privacy implications of a name visible
to all nearby scanners.

**Effectiveness against passive listeners.** Nominal for name reduction:
setting a non-identifying name (e.g., a random string) eliminates
name-based linkability, but the EIR still contains the CoD and service
UUIDs which provide corroborating device-class information. Setting the
name to an empty string via `HCI_Write_Local_Name` with a zero-length
payload is permitted and suppresses the name field from EIR; this is the
only complete mitigation.

**Effectiveness against active attackers.** Nominal — a Remote Name
Request can be responded to with any string the host chooses; the control
is fully operator-controllable.

**Failure modes.** On platforms where the Bluetooth device name is
synchronized with the user account display name (e.g., Apple ecosystem:
iPhone name = iCloud display name), changing the iCloud name propagates
to Bluetooth, but the linkage is non-obvious to users. Many enterprise
MDM deployments set device names to employee identifiers (HR number,
email prefix, full name) for asset management, inadvertently creating a
real-time personnel-presence signal at the RF layer.

**Related identifiers.** `bd-friendly-name`, `le-local-name` (LE Local
Name AD type is typically set to match; see that control).

---

### hci-write-cod — Class of Device control

**What it controls.** The 24-bit Class of Device value in the FHS packet
and EIR. CoD encodes three fields: Service Class (11 bits, bitmask of
services offered), Major Device Class (5 bits, broad category such as
Computer, Phone, Audio/Video), and Minor Device Class (6 bits, sub-type
within the major class) `[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4.
Together with the OUI from BD_ADDR, CoD enables fine-grained device
fingerprinting without any further interaction.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.26
(`HCI_Write_Class_Of_Device`). CoD values are assigned in
`[ref:bt-assigned-numbers]`.

**Default per spec.** No spec default; set at manufacture to accurately
reflect the device type per the assigned-numbers table
`[ref:bt-assigned-numbers]`.

**Real-world default.** Devices ship with CoD accurately set to their
device class (e.g., Audio/Video: Headset = 0x200404). The value is
typically never changed after manufacture. A passive observer can
distinguish a medical device (Major Device Class 0x09 = Health) from a
headset (0x04 = Audio/Video) without any pairing.

**Operator-accessible API.** `HCI_Write_Class_Of_Device` (OGF 0x03,
OCF 0x0024) accepts the 24-bit CoD value directly. BlueZ exposes this
via `hciconfig hci0 class 0xNNNNNN`. On mobile OSs, CoD is not exposed
to end-users; changing it requires kernel-level or privileged HCI access.
Setting CoD to `0x000000` (uncategorized) is valid per spec and suppresses
device-class fingerprinting at the cost of breaking profile discovery for
legacy SDP clients.

**Effectiveness against passive listeners.** Partial. CoD suppression
(zeroing the value) removes device-class fingerprinting from FHS and EIR.
However, OUI-based vendor identification from BD_ADDR remains, and the
Service Class bitmask reveals which protocols the device supports (e.g.,
bit 17 = Object Transfer Profile, bit 20 = Audio) independent of CoD.

**Effectiveness against active attackers.** Partial. An active attacker
can enumerate services via SDP regardless of CoD, making CoD manipulation
an incomplete defense against capability disclosure.

**Failure modes.** Some implementations validate that the CoD matches the
profiles registered with SDP and silently overwrite an operator-set CoD
with the correct value on host initialization. On such platforms,
`HCI_Write_Class_Of_Device` is effectively overridden by the Bluetooth
stack initialization sequence.

**Related identifiers.** `class-of-device`, `bd-addr`.

---

### hci-write-extended-inquiry-response — EIR content control

**What it controls.** The Extended Inquiry Response is a 240-byte payload
returned in the FHS response when the responding device indicates EIR
support (EIR flag in FHS). It carries AD-structure-formatted data
including the Local Name, Service UUID list, and Manufacturer Specific
Data — the same identifier surface as LE advertising but in the BR/EDR
inquiry context `[ref:bt-core-5-4]` Vol 3 Part C §8.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.3.56
(`HCI_Write_Extended_Inquiry_Response`). EIR content is described in
Vol 3 Part C §8.

**Default per spec.** EIR is optional. If the device sets the EIR bit in
FHS, it MUST be able to return EIR data. The content of the EIR is
host-controlled.

**Real-world default.** Devices that support EIR typically populate it with
the Local Name, complete Service UUID list, and Manufacturer Specific
Data. This maximizes discoverability and UX convenience but also maximizes
the passive-collection surface. <TODO: locate a published measurement of
EIR adoption rates in deployed BR/EDR device populations.>

**Operator-accessible API.** `HCI_Write_Extended_Inquiry_Response`
(OGF 0x03, OCF 0x0052) accepts the 240-byte EIR payload plus a 1-byte
FEC flag. BlueZ populates EIR automatically based on the registered
profiles; operators can override via a custom HCI command if they have
privileged HCI access. Mobile OSs do not expose EIR content editing to
developers or users.

**Effectiveness against passive listeners.** Nominal. Populating EIR
with only essential fields (omitting the Local Name and Manufacturer
Specific Data) reduces the identifier surface without breaking SDP-based
service discovery. Setting EIR to a zero-length payload is valid.

**Effectiveness against active attackers.** Nominal. An active attacker
who completes the page procedure and opens an SDP session can enumerate
services regardless of EIR content. EIR reduction is effective only
against passive inquiry-response sniffing.

**Failure modes.** Stack implementations that auto-populate EIR from the
SDP service records may re-inject service UUIDs and the local name on
each host connection, overriding a manually cleared EIR. The interaction
between `HCI_Write_Extended_Inquiry_Response` and stack-level EIR
re-population is implementation-specific and not always documented.

**Related identifiers.** `bd-friendly-name`, `eir-service-uuids`,
`eir-manufacturer-data`.

---

### connection-required — in-connection-only identifier suppression

**What it controls.** Several identifiers (LMP version + manufacturer ID,
LE Feature Set) are only disclosed during or after an active connection.
`connection-required` is not an active HCI control but the structural
property that these identifiers are gated behind connection establishment.
The effective control is refusing to accept connections from unknown
initiators.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part C §4.36
(`LMP_version_res`); Vol 6 Part B §2.4.2 (`LL_FEATURE_REQ/RSP`).

**Default per spec.** These PDUs are exchanged automatically during
connection negotiation; there is no opt-out.

**Real-world default.** Once a connection is established, both peers
exchange version and feature information unconditionally. This is
mandatory protocol behavior, not operator-configurable.

**Operator-accessible API.** The operator cannot suppress LMP version
disclosure or LL Feature exchange once a connection is accepted. The
only meaningful control is `HCI_Write_Scan_Enable` to refuse page
connections (non-connectable mode), combined with `HCI_LE_Set_Advertising_Enable`
to disable LE advertising, making the device unreachable.

**Effectiveness against passive listeners.** Strong — these identifiers
are not visible without an active connection, so a passive listener
observing advertising or inquiry channels does not see them.

**Effectiveness against active attackers.** Nominal — any attacker who
can initiate a connection receives these values unconditionally. The
KNOB attack `[ref:antonioli2019knob]` exploits the LMP-layer encryption
key size negotiation that is part of the same in-connection exchange.

**Failure modes.** Devices in General Discoverable + General Connectable
mode (the common default for consumer electronics) accept connections
from any initiator, making version and feature disclosure universal.

**Related identifiers.** `lmp-version`, `le-feature-set`.

---

## LE advertising controls

### advertising-disable — LE advertising on/off

**What it controls.** Whether the device emits any LE advertising PDUs.
With advertising disabled, the LE radio is silent on channels 37, 38, and
39. This is the most complete LE emission control short of physically
disabling the radio `[ref:bt-core-5-4]` Vol 2 Part E §7.8.9.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.9
(`HCI_LE_Set_Advertising_Enable`). For extended advertising: §7.8.56
(`HCI_LE_Set_Extended_Advertising_Enable`).

**Default per spec.** Advertising is disabled by default; the host must
explicitly enable it `[ref:bt-core-5-4]` Vol 2 Part E §7.8.9.

**Real-world default.** Peripheral devices (headsets, fitness trackers,
sensors, beacons) enable advertising immediately on power-on and maintain
it continuously. Smartphones typically enable advertising when a service
that requires discoverability (e.g., Find My, AirDrop, Nearby Share) is
active, or during pairing mode.

**Operator-accessible API.** `HCI_LE_Set_Advertising_Enable` (OGF 0x08,
OCF 0x000A) takes a single byte: 0x00 = disable, 0x01 = enable. Mobile
OSs: toggling Bluetooth off in the control panel sends
`HCI_LE_Set_Advertising_Enable(0x00)` followed by
`HCI_LE_Set_Scan_Enable(0x00)`. Turning "Airplane Mode" on typically
achieves the same. On embedded devices, advertising is controlled by the
application firmware; no user-accessible API typically exists.

**Effectiveness against passive listeners.** Strong when advertising is
fully disabled — no LE frames are emitted on the three advertising
channels. A passive listener observing those channels receives no
information about the device.

**Effectiveness against active attackers.** Strong — no advertising means
no way for an attacker to initiate discovery-based interaction. If the
BR/EDR radio is also non-discoverable and non-connectable, the device is
effectively invisible on the RF layer.

**Failure modes.** Some LE stacks implement "fast advertising" after a
connection is dropped, automatically re-enabling advertising without user
action. Devices that support multiple advertising sets (Extended
Advertising, Core 5.0+) may have one set disabled while another remains
active, creating a false impression of silence.

**Related identifiers.** `le-public-address`, `le-random-static`,
`le-rpa`, `le-local-name`, `le-service-uuids`, `le-manufacturer-data`.

---

### le-address-type-selection — public vs. random address choice

**What it controls.** Whether the device uses its IEEE-assigned public
address (`le-public-address`) or a random address (`le-random-static`,
`le-rpa`, or `le-non-resolvable-private`) in LE advertising PDUs. This
is the foundational privacy choice in the LE stack: a public address is
permanently linkable; a random address may or may not rotate.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §1.3; Vol 2 Part E
§7.8.4 (`HCI_LE_Set_Random_Address`), §7.8.5
(`HCI_LE_Set_Advertising_Parameters` — the `Own_Address_Type` field).

**Default per spec.** Core 5.4 does not mandate a default address type
for advertising. GAP recommends that privacy-capable devices use random
addresses `[ref:bt-core-5-4]` Vol 3 Part C §10.7.

**Real-world default.** Chipset-dependent. IoT sensors and beacons
commonly use the public address for compatibility. Modern smartphones
(iOS 14+, Android 10+) default to random addresses. Embedded medical
and industrial devices frequently use public addresses regardless of
privacy capability `[ref:becker2019ble]`.

**Operator-accessible API.** `HCI_LE_Set_Advertising_Parameters` (OGF
0x08, OCF 0x0006) includes `Own_Address_Type` (1 byte):
- `0x00` = public device address
- `0x01` = random device address (must have called `HCI_LE_Set_Random_Address` first)
- `0x02` = controller-generated RPA; fall back to public if no local IRK
- `0x03` = controller-generated RPA; fall back to random static if no local IRK
`[ref:bt-core-5-4]` Vol 2 Part E §7.8.5.

On mobile OSs, address type selection is handled by the OS-level Bluetooth
privacy policy and is not directly exposed to applications or users.

**Effectiveness against passive listeners.** Partial. Selecting any form
of random address prevents direct OUI-based vendor identification and
removes the permanent linkability of the public address. However, a
random-static address (type `0x01`) that does not rotate provides
long-term linkability equivalent to a public address in practice
`[ref:becker2019ble]`.

**Effectiveness against active attackers.** Partial. Random addresses
require an attacker to rely on payload content and behavior for
fingerprinting rather than the address. BIAS impersonation
`[ref:antonioli2020bias]` can succeed against incorrectly bonded devices
regardless of address type, because the attack targets the authentication
exchange, not address resolution.

**Failure modes.** `Own_Address_Type 0x02 / 0x03` (RPA) requires that
an IRK be loaded into the controller's resolving list. On some embedded
stacks, if no IRK is provisioned, the controller silently falls back to
the public address rather than generating a non-resolvable private address,
leaving the device permanently identified in production.

**Related identifiers.** `le-public-address`, `le-random-static`,
`le-rpa`, `le-non-resolvable-private`.

---

### hci-set-random-address — random address generation and refresh

**What it controls.** The random address value placed in the controller's
own-address register, used in advertising and connection initiation when
`Own_Address_Type = 0x01` (random static). For RPA, the analogous
mechanism is the controller-managed RPA generation via the IRK and the
timeout set by `HCI_LE_Set_Resolvable_Private_Address_Timeout`.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.4
(`HCI_LE_Set_Random_Address`).

**Default per spec.** No spec-mandated rotation schedule for random-static
addresses. The address is generated once and persists until
`HCI_LE_Set_Random_Address` is called again or the controller is reset
`[ref:bt-core-5-4]` Vol 2 Part E §7.8.4.

**Real-world default.** Random-static addresses are typically generated
once per controller reset. On most embedded platforms (Zephyr RTOS,
Nordic nRF5 SDK, ESP-IDF), the random-static address is generated from
a PRNG seeded at boot and does not change until the device is power-cycled.
Becker et al. (2019) confirmed that a substantial fraction of BLE devices
using random addresses showed no rotation across their measurement periods,
making them de facto permanent identifiers `[ref:becker2019ble]`.

**Operator-accessible API.** `HCI_LE_Set_Random_Address` (OGF 0x08,
OCF 0x0005) accepts the 48-bit address value. Advertising must be
disabled before calling this command. On Linux/BlueZ, the address can be
set via `hciconfig hci0 lerandaddr <addr>`. On mobile OSs, random-static
address generation is handled internally and is not exposed to
applications.

**Effectiveness against passive listeners.** Nominal if the address never
rotates (which is the typical case for embedded devices). A non-rotating
random-static address provides no additional privacy over a public address
from a passive-linkability standpoint. The only effective rotation
strategy is to call `HCI_LE_Set_Random_Address` with a freshly generated
value on a schedule aligned to the payload rotation discipline (see
`payload-rotation-discipline`).

**Effectiveness against active attackers.** Nominal for the same reason:
a stable random-static address is as linkable as a public address.

**Failure modes.** The most common failure mode is exactly the real-world
default: addresses are generated once at boot and never refreshed,
providing an illusion of randomness without any privacy benefit. Becker
et al. measured this empirically across a corpus of BLE devices and found
the majority of random-address users exhibited no rotation
`[ref:becker2019ble]`.

**Related identifiers.** `le-random-static`, `le-non-resolvable-private`.

---

### le-rpa-enable — Resolvable Private Address generation

**What it controls.** Whether the controller generates Resolvable Private
Addresses for advertising and connection initiation, rather than using the
device's public or random-static address. RPA generation requires that the
device has an IRK and that address resolution has been enabled in the
controller `[ref:bt-core-5-4]` Vol 6 Part B §1.3.2.2.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.77
(`HCI_LE_Set_Address_Resolution_Enable`); §7.8.38
(`HCI_LE_Add_Device_To_Resolving_List`). RPA format: Vol 6 Part B
§1.3.2.2.

**Default per spec.** Address resolution (and thus RPA generation for
own address) is disabled by default; it must be enabled explicitly
`[ref:bt-core-5-4]` Vol 2 Part E §7.8.77.

**Real-world default.** iOS 14+ (2020) and Android 10+ (2019) enable RPA
by default for device-initiated advertising when a paired peer's IRK is
present. For advertising to unpaired peers (e.g., Find My, AirDrop), the
platforms use a rotating non-resolvable-like construction that is
ecosystem-specific. Embedded devices (medical, IoT) rarely enable RPA due
to the complexity of provisioning IRKs and managing bonding state
`[ref:becker2019ble]`.

**Operator-accessible API.** `HCI_LE_Set_Address_Resolution_Enable`
(OGF 0x08, OCF 0x002D) enables the resolving list and RPA generation.
`HCI_LE_Add_Device_To_Resolving_List` (OGF 0x08, OCF 0x0027) loads a
peer's IRK (plus the local IRK and the peer identity address) to support
bidirectional RPA resolution. On mobile OSs, this is managed transparently
by the OS-level bonding subsystem.

**Effectiveness against passive listeners.** Partial. RPA prevents direct
address-based re-identification when the observer does not hold the IRK.
However, Becker et al. (2019) demonstrated that stable advertising payload
content (Local Name, Manufacturer Specific Data, TX Power, service UUIDs)
survives address rotation and enables cross-rotation re-identification even
without the IRK `[ref:becker2019ble]`. RPA alone is insufficient;
synchronized payload rotation is required.

**Effectiveness against active attackers.** Partial. An active attacker
with the IRK (obtained via IRK distribution during bonding, or through a
prior BIAS-type session key compromise `[ref:antonioli2020bias]`) can
resolve all past and future RPAs generated by a device, reconstructing
complete movement history.

**Failure modes.** RPA generation silently falls back to public address if
the IRK is not loaded in the resolving list and `Own_Address_Type` is
`0x02`. Payload correlation defeats RPA without payload rotation.
Heinrich et al. (2021) showed that the Apple Find-My ecosystem, which uses
an RPA-like construction, is still vulnerable to correlation attacks
against the manufacturer-data payload across address rotations
`[ref:heinrich2021openhaystack]`.

**Related identifiers.** `le-rpa`, `le-irk`.

---

### hci-set-rpa-timeout — RPA rotation interval

**What it controls.** The time interval after which the controller
generates a new Resolvable Private Address, replacing the current RPA
in all active advertising sets. This is the most studied LE privacy
control and the one where the gap between spec default and real-world
effectiveness is most clearly documented.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.45
(`HCI_LE_Set_Resolvable_Private_Address_Timeout`). The spec-mandated
default is 900 seconds (15 minutes) `[ref:bt-core-5-4]` Vol 3 Part C
§10.7.2.2. The valid range is 1 second to 3600 seconds
`[ref:bt-core-5-4]` Vol 2 Part E §7.8.45.

**Default per spec.** 900 seconds (15 minutes) `[ref:bt-core-5-4]`
Vol 3 Part C §10.7.2.2.

**Real-world default.** The 15-minute default is widely shipped as the
OS default on iOS and Android platforms that implement RPA. Becker et al.
(2019) conducted empirical measurements of BLE device behavior in a
real-world corpus and found that the 15-minute rotation interval is
insufficient to prevent identity tracking: stable payload fields (name,
service UUIDs, manufacturer data) allow a passive observer to link
successive RPAs across rotation boundaries with high confidence, rendering
the address rotation ineffective as a privacy control when payload
content is not simultaneously rotated `[ref:becker2019ble]`.

**Operator-accessible API.** `HCI_LE_Set_Resolvable_Private_Address_Timeout`
(OGF 0x08, OCF 0x002E) accepts a 16-bit value in seconds. BlueZ: exposed
via `bluetoothctl` or via direct HCI command. On iOS, the RPA timeout
is not configurable by applications; it is set at the OS level. On Android,
the value is an OS-managed constant not exposed to the Settings UI. On
embedded stacks (Zephyr, NimBLE), the timeout is a compile-time or
runtime configuration parameter.

**Effectiveness against passive listeners.** Nominal in isolation. The
15-minute default rotation does change the AdvA field observed by a
scanner, which prevents MAC-address-only tracking tools from building a
persistent identity record. However, Becker et al.'s measurement result
is the authoritative finding: payload-aware observers can link successive
RPAs without the IRK, making address rotation alone an insufficient
mitigation `[ref:becker2019ble]`. Shorter rotation intervals (e.g.,
60 seconds) reduce the window for time-bounded correlation but do not
eliminate it if payload fields remain stable.

**Effectiveness against active attackers.** Nominal. An attacker with a
stored IRK can resolve any RPA the device generates regardless of rotation
frequency. An attacker without the IRK but with payload correlation
capability is delayed, not stopped, by rotation.

**Failure modes.** Rotation only changes the address; it does not
automatically rotate the advertising payload. Any implementation that
rotates the address but not the payload content leaks a stable correlation
handle that is more reliable than the RPA itself in many environments
`[ref:becker2019ble]`. This is the most common failure mode in deployed
LE stacks.

**Related identifiers.** `le-rpa`.

---

### ll-privacy-mode — Network Privacy vs. Device Privacy

**What it controls.** When a peer device's entry is in the controller
resolving list, Privacy Mode determines whether the controller will accept
advertising from that peer using its identity address (non-private). In
Network Privacy mode (the default), the controller only processes
advertising from a peer if the peer uses an RPA resolvable to its known
IRK, or if the peer sends a non-resolvable non-connectable PDU. In Device
Privacy mode, the controller also accepts advertising from the peer's
identity address. The intent of Network Privacy mode is to ensure that
bonded peers cannot be tracked by using their identity address rather than
an RPA `[ref:bt-core-5-4]` Vol 6 Part B §4.7.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.80
(`HCI_LE_Set_Privacy_Mode`). Privacy modes defined in Vol 6 Part B §4.7.

**Default per spec.** Network Privacy mode when the peer is in the
resolving list `[ref:bt-core-5-4]` Vol 6 Part B §4.7.

**Real-world default.** Network Privacy mode is the default on platforms
that implement the resolving list (iOS, Android). On embedded platforms
without resolving-list support, Privacy Mode is inapplicable.

**Operator-accessible API.** `HCI_LE_Set_Privacy_Mode` (OGF 0x08,
OCF 0x004E) takes the identity address of a peer (already in the resolving
list) and a 1-byte mode: `0x00` = Network Privacy, `0x01` = Device Privacy.
Mobile OSs manage privacy mode transparently without an app-level API.

**Effectiveness against passive listeners.** Partial. Network Privacy mode
prevents a bonded peer from advertising with its identity address and
evading the privacy mechanism. This is a device-to-device control; it
does not affect how the local device chooses its own advertising address.

**Effectiveness against active attackers.** Partial. Protects against a
passive-aggressive attacker who forces a bonded device off RPA back to
identity address advertising. Does not protect against an attacker who
holds the IRK from bonding.

**Failure modes.** Device Privacy mode, if erroneously selected, allows a
bonded peer to advertise with its identity address, exposing the peer's
permanent identifier to any observer.

**Related identifiers.** `le-rpa`, `le-initiator-address`,
`le-scanner-address`.

---

### payload-rotation-discipline — synchronized payload rotation with address

**What it controls.** Whether the advertising payload content (Local Name,
Manufacturer Specific Data, Service UUIDs, TX Power) is changed or cleared
in coordination with each RPA rotation. This is not an HCI command; it is
a host-level application/OS policy discipline. It is the most critical
missing control in deployed LE stacks.

**Spec reference.** Core 5.4 does not mandate payload rotation. GAP
recommends that privacy-sensitive implementations avoid placing stable
identifiers in advertising data alongside RPAs `[ref:bt-core-5-4]` Vol 3
Part C §10.7. The spec acknowledges that payload stability can defeat
address privacy but provides no enforcement mechanism.

**Default per spec.** No default or mandate.

**Real-world default.** Payload fields are not rotated. Becker et al.
(2019) is the foundational measurement: device names, service UUIDs,
manufacturer data Company Identifiers, and TX Power values remain stable
across hundreds of RPA rotation cycles in real-world devices, enabling
cross-rotation re-identification with high confidence `[ref:becker2019ble]`.
Heinrich et al. (2022) demonstrated the same property in the AirTag
ecosystem, where the manufacturer data payload was the primary correlation
handle `[ref:heinrich2022airguard]`. Heinrich et al. (2021) showed that
the Apple Find-My payload structure, though obfuscated, retained
sufficient structure to enable tracking across rotation cycles
`[ref:heinrich2021openhaystack]`.

**Operator-accessible API.** `HCI_LE_Set_Advertising_Data` (OGF 0x08,
OCF 0x0008) and `HCI_LE_Set_Scan_Response_Data` (OGF 0x08, OCF 0x0009):
these must be called with new content synchronized to each
`HCI_LE_Set_Resolvable_Private_Address_Timeout` expiry. The host must
implement the rotation callback and issue new advertising data atomically
with the address change. No OS exposes this as a user-level control; it
is an implementation policy that must be designed into the application
stack. iOS 14 implemented payload rotation for iOS-native advertising
contexts; third-party apps using CoreBluetooth do not automatically get
payload rotation.

**Effectiveness against passive listeners.** Strong when implemented
correctly (address and payload rotated atomically, no stable fields
retained across rotation cycles). Nominal as currently deployed in the
majority of BLE peripherals.

**Effectiveness against active attackers.** Strong when correctly
implemented. An attacker without the IRK and without stable payload
content cannot link successive advertising sessions.

**Failure modes.** Partial payload rotation (rotating the address but
retaining a stable Company Identifier in manufacturer data, or a stable
TX Power level) leaves correlation handles that may be sufficient for
re-identification in a low-density environment. This is the documented
real-world failure mode for the majority of deployed privacy-capable BLE
devices `[ref:becker2019ble]`.

**Related identifiers.** `le-local-name`, `le-manufacturer-data`,
`le-service-uuids`, `le-tx-power`, `le-rpa`, `le-non-resolvable-private`.

---

### hci-set-advertising-data — LE advertising payload composition

**What it controls.** The content of the AdvData and ScanRspData fields
in LE advertising PDUs. This control gates which identifiers are included
in the advertising payload, independently of address type.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.7
(`HCI_LE_Set_Advertising_Data`); §7.8.8
(`HCI_LE_Set_Scan_Response_Data`). For extended advertising: §7.8.54
(`HCI_LE_Set_Extended_Advertising_Data`).

**Default per spec.** Content is application-defined; no default
mandated. Flags AD type (`0x01`) is recommended for discoverability
signaling.

**Real-world default.** Applications and OS-level profiles populate
AdvData with the minimum required for the target profile (e.g., the GATT
Health Device Profile mandates specific Service UUIDs in advertising).
Consumer Bluetooth devices commonly include Local Name, Service UUIDs,
and Manufacturer Specific Data in AdvData without evaluating the
identifier cost of each field.

**Operator-accessible API.** `HCI_LE_Set_Advertising_Data` and
`HCI_LE_Set_Scan_Response_Data` are available to any privileged HCI
client. Mobile OS APIs (CoreBluetooth on iOS; BluetoothGatt on Android)
expose advertising data composition to application developers; end-users
have no control over what third-party apps include in their advertising
data.

**Effectiveness against passive listeners.** Nominal overall, but strong
per-field: omitting the Local Name from AdvData removes name-based
re-identification; omitting Manufacturer Specific Data removes Company
Identifier-based fingerprinting. Each omission is effective for that
specific field but other fields may still provide correlation handles.

**Effectiveness against active attackers.** Nominal. An active attacker
who connects can enumerate services via GATT and recover profile identity
regardless of advertising data content.

**Failure modes.** Profile specifications (e.g., GATT Health Device
Profile, Apple Proximity protocol) mandate specific AD types in
advertising data; devices that must be interoperable with those profiles
cannot omit the mandated fields. Compatibility requirements constrain
the operator's ability to reduce advertising data to a minimal set.

**Related identifiers.** `le-local-name`, `le-service-uuids`,
`le-manufacturer-data`, `le-tx-power`.

---

### name-omission-policy — suppress Local Name from LE advertising

**What it controls.** Whether the Local Name AD type (`0x08` Shortened
Local Name or `0x09` Complete Local Name) is included in AdvData or
ScanRspData. This is a sub-policy of `hci-set-advertising-data` that
specifically governs the highest-privacy-impact single AD type.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1.2 (Local Name
AD type); `[ref:bt-assigned-numbers]` (AD type codes).

**Default per spec.** No mandate; inclusion is optional for GAP
discoverability. For generic access profiles, the device name should be
accessible but is not required in advertising data.

**Real-world default.** Consumer Bluetooth devices almost universally
include the Local Name in at least the SCAN_RSP payload to support UI
display during pairing. Many include it directly in ADV_IND AdvData.
Becker et al. (2019) identified device name as one of the most
discriminating stable identifiers across their corpus `[ref:becker2019ble]`.

**Operator-accessible API.** Advertising data composition via
`HCI_LE_Set_Advertising_Data` / `HCI_LE_Set_Scan_Response_Data`. Omitting
the Local Name AD type from both the primary advertising PDU and the scan
response suppresses name disclosure on the advertising channel. The name
remains retrievable via GATT Read Characteristic (Device Name characteristic,
UUID 0x2A00) for an active attacker who connects.

**Effectiveness against passive listeners.** Strong: name omission from
advertising removes the most human-interpretable identifier from the
passive-collection surface. Combined with `hci-write-local-name` setting
a non-identifying value, name-based targeting is effectively prevented.

**Effectiveness against active attackers.** Nominal: the Device Name GATT
characteristic is typically readable without authentication.

**Failure modes.** Active scan (`SCAN_REQ`) elicits the SCAN_RSP, which
may contain the Local Name even when it is absent from the primary ADV
payload. Both locations must be cleared to achieve name suppression. Some
OS-level profiles automatically populate the SCAN_RSP with the device name
without application control.

**Related identifiers.** `le-local-name`, `bd-friendly-name`.

---

### service-uuid-omission-policy — suppress Service UUIDs from LE advertising

**What it controls.** Whether Service UUID AD types (`0x02`/`0x03` for
16-bit UUIDs, `0x06`/`0x07` for 128-bit UUIDs) are included in advertising
data. Service UUIDs function as device-class fingerprints: a CGM GATT
Service UUID (`0x181F`) identifies the device as a continuous glucose
monitor; a Heart Rate Service UUID (`0x180D`) identifies a cardiac monitor.
In many medical and health applications, the service UUID is a
HIPAA-adjacent disclosure `[ref:bt-core-5-4]` Vol 3 Part C §11.1.1.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1.1; `[ref:bt-assigned-numbers]`.

**Default per spec.** Service UUIDs are recommended in advertising data
for discoverability but are not mandatory for device operation.

**Real-world default.** Health and fitness devices universally include
their primary service UUID in advertising data to enable automatic profile
recognition by companion apps. Consumer IoT devices follow the same
pattern.

**Operator-accessible API.** Same as `hci-set-advertising-data`. Profile
interoperability requirements (e.g., the GATT CGM profile mandates the
CGM service UUID in advertising) constrain the ability to omit UUIDs for
devices that must be discovered by generic scanner apps.

**Effectiveness against passive listeners.** Strong for devices not bound
by profile interoperability requirements. A device that does not include
its service UUID in advertising data cannot be classified by profile from
passive observation alone.

**Effectiveness against active attackers.** Nominal: GATT service discovery
after connection reveals all services.

**Failure modes.** Profile specifications frequently mandate UUID inclusion
in advertising data as a SHOULD or SHALL requirement. Devices that omit
mandated UUIDs may not be discovered by profile-conformant scanners.

**Related identifiers.** `le-service-uuids`, `eir-service-uuids`.

---

### manufacturer-data-omission-policy — suppress Manufacturer Specific Data

**What it controls.** Whether the Manufacturer Specific Data AD type
(`0xFF`) is included in LE advertising data. The Company Identifier
(lower two bytes of the `0xFF` AD type, from `[ref:bt-assigned-numbers]`)
is a 16-bit value that maps to a registered company — effectively a
vendor-level OUI for the advertising payload. Even without the remaining
payload bytes, the Company Identifier alone narrows the device to a
manufacturer, often pinpointing device model in combination with CoD.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1.4;
`[ref:bt-assigned-numbers]` (Company Identifiers).

**Default per spec.** Optional; vendor-defined.

**Real-world default.** Apple devices include manufacturer data in most
advertising contexts (the Apple-specific proximity format using Company
ID `0x004C`). Fitness trackers, hearing aids, and wearables commonly
include manufacturer data. Heinrich et al. (2021) showed that the Apple
Find-My manufacturer-data payload is the primary correlation handle
across address rotations in that ecosystem `[ref:heinrich2021openhaystack]`.

**Operator-accessible API.** Same as `hci-set-advertising-data`. For
applications that define their own manufacturer data format (GATT custom
profiles), omission is straightforward. For devices implementing
ecosystem-specific protocols (Apple Find-My, Google FMDN, Samsung Find),
manufacturer data inclusion is mandatory.

**Effectiveness against passive listeners.** Strong when omitted. Company
Identifier omission removes the primary vendor fingerprint from the LE
advertising surface.

**Effectiveness against active attackers.** Nominal: GATT
`HCI_Read_Remote_Version_Information` reveals Company ID in the LL Version
Indication, independent of advertising data.

**Failure modes.** Ecosystem membership (Find-My, FMDN, Samsung Find)
mandates manufacturer data inclusion; devices in these ecosystems cannot
omit it. The payload may be obfuscated but the Company Identifier
(first two bytes) is visible in the clear `[ref:heinrich2021openhaystack]`.

**Related identifiers.** `le-manufacturer-data`, `eir-manufacturer-data`.

---

### tx-power-omission-policy — suppress TX Power from LE advertising

**What it controls.** Whether the TX Power Level AD type (`0x0A`) is
included in advertising data. TX Power is a 1-byte signed integer in dBm
that is used by receivers to estimate path-loss distance to the advertiser.
When combined with multiple RSSI observations, TX Power enables
geolocation `[ref:bt-core-5-4]` Vol 3 Part C §11.1.5.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part C §11.1.5;
`[ref:bt-assigned-numbers]`.

**Default per spec.** Optional.

**Real-world default.** Proximity-aware applications (beacons, AirDrop,
Find-My-style protocols) include TX Power. Health and fitness devices
typically do not. Becker et al. (2019) observed TX Power as a contributing
factor in multi-field fingerprints alongside advertising interval
`[ref:becker2019ble]`.

**Operator-accessible API.** Same as `hci-set-advertising-data`. On
Extended Advertising, TX Power can also be set per advertising set via
`HCI_LE_Set_Extended_Advertising_Parameters`.

**Effectiveness against passive listeners.** Partial. TX Power omission
prevents passive distance estimation and removes one component of the
multi-factor fingerprint. However, a receiver with a calibrated reference
can still estimate range from RSSI alone given enough samples.

**Effectiveness against active attackers.** Partial. TX Power is not
session-critical; its omission does not impede connection or pairing.

**Failure modes.** Proximity profiles (Apple iBeacon, Google Eddystone)
mandate TX Power for the ranging function. Devices in those profiles
cannot omit it without breaking interoperability.

**Related identifiers.** `le-tx-power`.

---

### adv-type-selection — advertising PDU type selection

**What it controls.** Which advertising PDU type the device uses:
ADV_IND (connectable, scannable), ADV_DIRECT_IND (directed),
ADV_NONCONN_IND (non-connectable, non-scannable, broadcaster),
ADV_SCAN_IND (scannable, non-connectable). The choice affects both the
identifier surface and the active-attacker surface. ADV_DIRECT_IND in
particular exposes the TargetA (the Central's address) to all observers
on the advertising channel, creating a mutual-identifier disclosure.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1;
Vol 2 Part E §7.8.5 (`HCI_LE_Set_Advertising_Parameters`, `Advertising_Type` field).

**Default per spec.** ADV_IND (connectable, scannable) is the most common
default for peripherals; ADV_NONCONN_IND is used for broadcaster-only roles.

**Real-world default.** Peripherals use ADV_IND by default. ADV_DIRECT_IND
with high-duty-cycle is used for rapid reconnection after a known Central
is present, exposing TargetA.

**Operator-accessible API.** `HCI_LE_Set_Advertising_Parameters`
`Advertising_Type` field (1 byte): `0x00` = ADV_IND, `0x01` = ADV_DIRECT_IND
(high duty cycle), `0x02` = ADV_SCAN_IND, `0x03` = ADV_NONCONN_IND,
`0x04` = ADV_DIRECT_IND (low duty cycle) `[ref:bt-core-5-4]`
Vol 2 Part E §7.8.5.

**Effectiveness against passive listeners.** Partial. Choosing ADV_NONCONN_IND
prevents SCAN_REQ / SCAN_RSP exchanges, eliminating the TargetA and ScanA
disclosures. It also prevents the active scanner from soliciting additional
data via SCAN_RSP.

**Effectiveness against active attackers.** Partial. ADV_NONCONN_IND
rejects CONNECT_IND, making the device unreachable by connection-based
attackers. This trades connectivity for privacy.

**Failure modes.** ADV_DIRECT_IND used for fast reconnection exposes the
Central's identity (TargetA) to all observers, even if the Central uses
an RPA, because the bond relationship between AdvA and TargetA is
observable.

**Related identifiers.** `le-target-address`, `le-scanner-address`.

---

### passive-scan-mode — suppress SCAN_REQ emission

**What it controls.** Whether the scanning device sends SCAN_REQ PDUs
to solicit SCAN_RSP data. In passive-scan mode, the scanner only listens;
it does not transmit. In active-scan mode, the scanner sends SCAN_REQ,
which discloses the scanner's own address (ScanA) to all observers on
the advertising channel — creating a witnessed-proximity record: "scanner
X was in range of advertiser Y at time T."

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.10
(`HCI_LE_Set_Scan_Parameters`, `LE_Scan_Type` field):
`0x00` = passive, `0x01` = active.

**Default per spec.** No default mandated; application-defined.

**Real-world default.** Mobile OSs (iOS, Android) use active scanning
when discovering new devices for pairing, and passive scanning in some
background contexts. The ScanA address is the OS-managed random address,
so on modern platforms ScanA is typically an RPA. On embedded platforms,
active scanning is common and ScanA is often the public address.

**Operator-accessible API.** `HCI_LE_Set_Scan_Parameters` (OGF 0x08,
OCF 0x000B): LE_Scan_Type byte. Platform-level APIs: BlueZ
`bluetoothctl scan on` defaults to active; passive mode requires
direct HCI access.

**Effectiveness against passive listeners.** Strong for the scanner's own
privacy: passive scan mode prevents ScanA emission, removing the scanner
from any observer's witnessed-proximity graph.

**Effectiveness against active attackers.** Strong: passive scanning
generates no transmissions and is RF-silent from the scanner's perspective.

**Failure modes.** Passive scanning prevents collection of SCAN_RSP data,
which in some profile contexts carries essential service information.
Applications that require SCAN_RSP data (e.g., reading the Local Name
from devices that only include it in SCAN_RSP) cannot use passive scanning
without losing that information.

**Related identifiers.** `le-scanner-address`.

---

### ext-adv-set-minimization — minimize Extended Advertising set count

**What it controls.** The number of simultaneous Extended Advertising
sets active at any time. Each advertising set has an independent SID
(Set ID, 4 bits) within AdvDataInfo. Multiple active sets increase the
identifier surface: each SID combined with the AdvA provides a more
granular tracking target than a single advertising set.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.4.9 (AdvDataInfo
SID field); Vol 2 Part E §7.8.53 (`HCI_LE_Set_Extended_Advertising_Parameters`).

**Default per spec.** No restriction on the number of advertising sets;
up to the controller's maximum supported count.

**Real-world default.** Devices using Extended Advertising for multiple
simultaneous roles (e.g., advertising as a peripheral on one set and a
broadcaster on another) may run two or more sets concurrently.

**Operator-accessible API.** `HCI_LE_Set_Extended_Advertising_Enable`
(OGF 0x08, OCF 0x0039) enables or disables individual advertising sets.
Reducing the number of active sets is an application-level decision.

**Effectiveness against passive listeners.** Partial. Minimizing
advertising sets reduces the SID-based tracking surface. The primary
address-type control (`le-rpa-enable`) has a larger impact.

**Effectiveness against active attackers.** Nominal.

**Failure modes.** Some profiles (LE Audio Auracast broadcast combined
with peripheral advertising) require multiple simultaneous advertising
sets by design.

**Related identifiers.** `le-advertising-set-id`.

---

## LE pairing and key-management controls

### le-secure-connections-pairing — LE Secure Connections enforcement

**What it controls.** Whether the device uses LE Secure Connections (LESC,
using P-256 ECDH) rather than LE Legacy pairing (using a shared temporary
key TK). Legacy pairing is vulnerable to passive eavesdropping when Just
Works association model is used, and to active MITM attacks if the TK is
derivable (6-digit passkey → 1,000,000 possible values). LESC with
Numeric Comparison or Passkey Entry binds the session to a MITM-resistant
shared secret `[ref:bt-core-5-4]` Vol 3 Part H §2.3.5.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part H §2.3.5 (LESC);
SMP Pairing Feature Exchange: AuthReq byte, SC bit (bit 3); Vol 2 Part E
§7.8.22 (`HCI_LE_Set_Event_Mask`).

**Default per spec.** LESC is negotiated: the initiator and responder both
set the SC bit in AuthReq; if both set it, LESC is used. If either clears
it, legacy pairing is used `[ref:bt-core-5-4]` Vol 3 Part H §3.5.1.

**Real-world default.** Modern mobile OSs (iOS, Android 9+) negotiate LESC
when the peer supports it. Many embedded devices (RTOS-based peripherals,
older IoT SoCs) do not implement LESC, falling back to legacy pairing.
The BIAS attack `[ref:antonioli2020bias]` exploits the legacy
authentication path in devices that support both BR/EDR Secure Connections
and a legacy fallback.

**Operator-accessible API.** SMP configuration in the host stack. BlueZ:
`/etc/bluetooth/main.conf` → `JustWorksRepairing` and SC flags. iOS and
Android: not exposed to application developers; managed by OS. Embedded
stacks (Zephyr, NimBLE): compile-time `CONFIG_BT_SMP_SC_PAIR_ONLY` or
equivalent flags enforce LESC-only pairing.

**Effectiveness against passive listeners.** Strong when LESC with an
authenticated association model (Numeric Comparison or Passkey Entry) is
used: the P-256 ECDH exchange is not vulnerable to passive key recovery.
The SMP Feature Exchange that precedes ECDH is cleartext and reveals IO
Capability, MITM requirement, and SC flag to any observer.

**Effectiveness against active attackers.** Strong when IO Capability
selects an authenticated association model. Just Works LESC (IO Capability
NoInputNoOutput + NoInputNoOutput) provides forward secrecy but no MITM
resistance — an active attacker can perform a protocol-conformant MITM.

**Failure modes.** If either peer does not support LESC, the stack falls
back to legacy pairing. An adversary who can inject a spoofed Pairing
Response with SC=0 during the Feature Exchange may force legacy-mode
downgrade; this is mitigated by requiring LESC-only at the host level.
The BIAS attack `[ref:antonioli2020bias]` demonstrates that even LESC
device authentication can be bypassed when the mutual authentication
phase is not properly enforced in the BR/EDR handshake.

**Related identifiers.** `le-irk`, `le-rpa`.

---

### irk-distribution-flag — IRK distribution during bonding

**What it controls.** Whether the device distributes its Identity Resolving
Key (IRK) and Identity Address to the bonding peer during the SMP key
distribution phase. The IRK is the cryptographic material that enables an
authorized peer to resolve the device's RPAs. It is also the material that
enables an attacker who obtains it (e.g., via BIAS `[ref:antonioli2020bias]`)
to resolve all past and future RPAs generated by the device.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part H §3.6.1 (IRK);
SMP Pairing Feature Exchange: Initiator Key Distribution / Responder Key
Distribution bytes (IdKey bit, bit 1) `[ref:bt-core-5-4]` Vol 3 Part H
§3.5.1.

**Default per spec.** IRK distribution is optional; the device sets the
IdKey bit to indicate it will distribute its IRK. The spec recommends IRK
distribution when privacy is supported `[ref:bt-core-5-4]` Vol 3 Part H
§2.4.6.

**Real-world default.** IRK distribution is enabled by default on iOS and
Android when the device uses RPA. IRK is distributed during bonding to
enable the peer to resolve future RPAs. This means every bonded peer holds
the IRK, expanding the trust perimeter to the number of bonded peers.

**Operator-accessible API.** SMP key distribution flags are set in the
host pairing configuration. BlueZ: `GAP_Settings → Identity_Resolving_Key`.
Mobile OSs: managed by OS, not exposed to applications. Embedded stacks:
compile-time or runtime configuration of key distribution bitmasks.

**Effectiveness against passive listeners.** Nominal — IRK is exchanged
only after a connection and pairing phase, not observable by a passive
listener. The effect of this control is on the post-bonding trust model.

**Effectiveness against active attackers.** Partial — limiting IRK
distribution to a minimal set of bonded peers reduces the number of
parties who can resolve the device's RPAs. However, any single
compromised bonded peer with the IRK can reconstruct the device's full
movement history from archived RPA observations.

**Failure modes.** BIAS-type session key compromise `[ref:antonioli2020bias]`
can allow an attacker to complete a bonding exchange without the user's
authorization, obtaining the IRK without legitimate pairing. Devices that
do not require MITM protection during pairing (Just Works) are particularly
vulnerable.

**Related identifiers.** `le-irk`, `le-rpa`.

---

## LE connection and link controls

### connection-lifetime-control — manage connected-session duration and teardown

**What it controls.** The duration for which a LE connection, and its
associated Access Address (AA), remains active. The AA is a stable
per-session pseudonym observable to any receiver that can follow the
data-channel hop sequence. Shorter connection lifetimes reduce the
window for AA-based tracking and hop-sequence injection
`[ref:cayre2021injectable]`.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §4.5 (connection
parameter update); Vol 2 Part E §7.8.18 (`HCI_LE_Read_Remote_Used_Features`);
the Supervision Timeout in CONNECT_IND terminates the connection if no
events occur.

**Default per spec.** Connection lifetime is determined by application
logic and the supervision timeout; no spec-mandated maximum.

**Real-world default.** Applications maintain connections for as long as
the application is active. Wearable health devices maintain persistent
connections for continuous data streaming (hours to days).

**Operator-accessible API.** `HCI_LE_Set_Data_Length` (OGF 0x08, OCF 0x0022)
and `LL_CONNECTION_PARAM_REQ` / `LL_CONNECTION_PARAM_RSP` allow parameter
updates. The host calls `HCI_Disconnect` (OGF 0x01, OCF 0x0006) to
terminate a connection voluntarily, causing a new AA to be negotiated on
the next connection.

**Effectiveness against passive listeners.** Partial. Shorter connection
lifetimes provide a moving AA target, reducing the utility of captured
AA values from CONNECT_IND frames.

**Effectiveness against active attackers.** Partial. A shorter connection
lifetime reduces the InjectaBLE `[ref:cayre2021injectable]` attack window,
which requires following the data-channel hop sequence for the duration
of the connection.

**Failure modes.** Applications with continuous data requirements (CGM,
heart-rate streaming) cannot shorten connection lifetimes without breaking
functionality. The AA remains stable across the entire connection lifetime
regardless of address rotation.

**Related identifiers.** `le-access-address`, `le-audio-cis-id`,
`le-conn-params`.

---

### connection-parameter-negotiation — connection interval and hop parameter selection

**What it controls.** The connection interval, peripheral latency, and
supervision timeout negotiated in CONNECT_IND. The hop increment (5 bits
in LLData) is also visible in CONNECT_IND and contributes to the
hop-sequence fingerprint used in InjectaBLE-class attacks
`[ref:cayre2021injectable]`. The connection interval additionally
determines the data-rate and power tradeoffs that contribute to
device-class fingerprinting.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1 (CONNECT_IND
LLData); Vol 2 Part E §7.8.12 (`HCI_LE_Create_Connection`) for Central-side
parameters.

**Default per spec.** Negotiated by the Central. Peripheral requests updates
via `LL_CONNECTION_PARAM_REQ`.

**Real-world default.** Connection intervals are profile-defined: low-power
sensors use 1–4 second intervals; audio profiles use 7.5–10 ms intervals.
The hop increment is randomly selected by the Central from the valid range
(5–16) per Core 5.4 `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1.

**Operator-accessible API.** Central: `HCI_LE_Create_Connection` connection
interval parameters. Peripheral: `HCI_LE_Connection_Update` (OGF 0x08,
OCF 0x0013) or via host-level `LL_CONNECTION_PARAM_REQ`.

**Effectiveness against passive listeners.** Nominal. Connection parameters
are disclosed in CONNECT_IND in cleartext regardless of operator choice;
the control governs negotiated values, not disclosure.

**Effectiveness against active attackers.** Nominal. Hop increment
selection is random per spec; operators have no direct control over the
randomization source.

**Failure modes.** Non-random hop increment generation (e.g., deterministic
PRNG in embedded implementations) reduces the attack cost for hop-sequence
prediction in InjectaBLE-class scenarios `[ref:cayre2021injectable]`.

**Related identifiers.** `le-conn-params`, `le-channel-map`.

---

### hci-le-set-host-channel-classification — channel map control

**What it controls.** Which of the 37 LE data channels are marked as
usable in the connection's channel map (ChM in CONNECT_IND). Channels
can be disabled by the host to avoid specific frequency ranges (e.g.,
interference avoidance), but this also narrows the hop space, potentially
reducing the security of the pseudorandom hop sequence.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.19
(`HCI_LE_Set_Host_Channel_Classification`). The host provides a 37-bit
bitmask; at least 2 channels must remain enabled.

**Default per spec.** All 37 channels enabled.

**Real-world default.** All 37 channels enabled in most deployments;
adaptive frequency hopping (AFH) may disable channels based on coexistence
interference detection.

**Operator-accessible API.** `HCI_LE_Set_Host_Channel_Classification`
(OGF 0x08, OCF 0x0014). Standard AFH is controller-managed; the HCI
command allows the host to provide additional guidance.

**Effectiveness against passive listeners.** Nominal. Disabling channels
narrows the hop space and can make the hop sequence easier to follow.

**Effectiveness against active attackers.** Nominal. A narrow channel map
reduces the scan cost for an attacker attempting to follow data-channel
traffic.

**Failure modes.** Excessive channel disabling (e.g., fewer than 8–10
channels) has been shown to weaken hop-sequence unpredictability in
adjacent-band interference scenarios; no specific published measurement
is available for the security impact of minimal channel maps in LE. <TODO:
locate a primary source quantifying hop-sequence predictability as a
function of enabled channel count in LE AFH.>

**Related identifiers.** `le-channel-map`, `le-conn-params`.

---

### hci-le-set-connectionless-cte-transmit-enable — Constant Tone Extension control

**What it controls.** Whether the device transmits Constant Tone Extension
(CTE) fields in connectionless advertising PDUs. CTE is the physical-layer
mechanism for Direction Finding (AoA/AoD), enabling angle-of-arrival or
angle-of-departure based positioning of the transmitter. A CTE transmitter
is actively assisting observers in physically locating the device.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.83
(`HCI_LE_Set_Connectionless_CTE_Transmit_Enable`); CTE format: Vol 6
Part B §2.3.4.9 (CTEInfo field).

**Default per spec.** CTE is disabled by default; must be explicitly
enabled `[ref:bt-core-5-4]` Vol 2 Part E §7.8.83.

**Real-world default.** CTE is rarely deployed outside specialized
Direction Finding infrastructure (indoor positioning systems, asset
tracking with AoA anchors). Consumer devices do not transmit CTE.

**Operator-accessible API.** `HCI_LE_Set_Connectionless_CTE_Transmit_Enable`
(OGF 0x08, OCF 0x0051): enable/disable CTE transmission for
connectionless advertising sets. Also requires
`HCI_LE_Set_Connectionless_CTE_Transmit_Parameters` (OGF 0x08, OCF 0x0051
— note: distinct OCF in spec) to configure CTE type and length.

**Effectiveness against passive listeners.** Partial. CTE-capable receivers
(specialized DF hardware) can use CTE for precise geolocation of the
transmitter. Disabling CTE removes this capability. Standard passive
scanners without DF hardware receive the CTEInfo field but cannot process
the CTE itself.

**Effectiveness against active attackers.** Partial. CTE-equipped attackers
gain precise physical location information from CTE transmitters that
passive attackers cannot derive from RSSI alone.

**Failure modes.** Asset tracking and indoor positioning applications
require CTE by design. Operators deploying DF infrastructure accept
continuous transmitter locatability as a feature.

**Related identifiers.** `le-cte-info`.

---

## LE Audio controls

### le-audio-bis-controls — BIS broadcast configuration and encryption

**What it controls.** Whether a Broadcast Isochronous Stream (BIS) is
active, how many BIS streams are in a Broadcast Isochronous Group (BIG),
and whether the broadcast is encrypted with a Broadcast_Code. An
unencrypted BIS is receivable by any LE Audio-capable device in range;
an encrypted BIS requires the Broadcast_Code for decryption
`[ref:bt-core-5-4]` Vol 6 Part B §2.7.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §7.8.103
(`HCI_LE_Create_BIG`); Vol 6 Part B §4.4.2 (BIS encryption).

**Default per spec.** BIG creation parameters include Encryption flag and
Broadcast_Code. Default is unencrypted unless the application sets
Encryption=1 and provides a 16-byte Broadcast_Code.

**Real-world default.** Auracast public broadcast (the primary Auracast
use case) is unencrypted by design: any nearby device can receive the
audio. Encrypted Auracast (for conference or private venue use) requires
out-of-band Broadcast_Code distribution.

**Operator-accessible API.** `HCI_LE_Create_BIG` Encryption parameter
and Broadcast_Code field. Application-layer: the Auracast profile defines
how Broadcast_Code is displayed (QR code, NFC, companion app) for
authorized Assistants.

**Effectiveness against passive listeners.** Strong when encrypted with
a non-trivially guessable Broadcast_Code. Nominal for unencrypted Auracast.

**Effectiveness against active attackers.** Strong for BIS encryption:
without the Broadcast_Code, audio content is unintelligible. Key
management and out-of-band distribution security is outside the Bluetooth
spec scope.

**Failure modes.** A Broadcast_Code that is publicly posted (e.g., on a
signage QR code) provides no meaningful access control for determined
attackers in the coverage area.

**Related identifiers.** `le-audio-bis-id`, `le-audio-broadcast-id`,
`le-audio-broadcast-code`.

---

### broadcast-code-out-of-band-distribution — Broadcast_Code distribution posture

**What it controls.** How the Broadcast_Code (128-bit symmetric key for
BIS encryption) is delivered to authorized listeners. The Broadcast_Code
itself is never transmitted over the BLE air interface in the Core spec;
its security depends entirely on the out-of-band distribution channel.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2 (Broadcast_Code);
the Basic Audio Profile and Auracast profile define distribution mechanisms
as Bluetooth Profile Specifications (referenced in `[ref:bt-core-5-4]`
but not reproduced here).

**Default per spec.** Out-of-band distribution; no in-band mechanism
defined in Core 5.4.

**Real-world default.** Distribution via QR code, NFC, companion app, or
verbal communication, depending on deployment context. <TODO: locate a
published security analysis of Auracast Broadcast_Code distribution
mechanisms and their vulnerability to capture/replay.>

**Operator-accessible API.** Application-defined. The Broadcast_Code is
a 16-byte value passed to `HCI_LE_Create_BIG` by the Broadcaster; the
Broadcaster application controls how this value is created and shared.

**Effectiveness against passive listeners.** Strong assuming the OOB
channel is secure (NFC, encrypted companion app). Nominal if the OOB
channel is public (QR code posted in a venue).

**Effectiveness against active attackers.** Determined by OOB channel
security, not by the Bluetooth encryption itself. AES-128 in the CCM
construction used by BIS is cryptographically strong `[ref:bt-core-5-4]`
Vol 6 Part B §2.7.

**Failure modes.** QR-code distribution (the most common UX pattern)
allows any observer who photographs the code to obtain the Broadcast_Code.
Code rotation on a scheduled basis (see `broadcast-code-rotation-policy`)
partially mitigates exposure duration.

**Related identifiers.** `le-audio-broadcast-code`, `le-audio-bis-id`.

---

### broadcast-code-rotation-policy — Broadcast_Code rotation schedule

**What it controls.** How frequently the Broadcast_Code is changed. A
static Broadcast_Code used indefinitely allows any past observer who
captured it to decrypt all future and historical BIS recordings. Periodic
rotation limits exposure windows.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2. The Core
specification does not mandate any rotation schedule for the Broadcast_Code.

**Default per spec.** No rotation mandate.

**Real-world default.** Rotation schedules are implementation-defined and
rarely documented. Static Broadcast_Code per deployment context (e.g., a
venue using the same code for a season) is the typical observed pattern.
<TODO: locate a published study or security advisory documenting
Broadcast_Code rotation practices in deployed Auracast implementations.>

**Operator-accessible API.** Application-defined: the Broadcaster must
call `HCI_LE_Terminate_BIG` and then `HCI_LE_Create_BIG` with a new
Broadcast_Code and repeat the OOB distribution process. There is no
in-band key-rotation mechanism in Core 5.4.

**Effectiveness against passive listeners.** Partial. Rotation limits the
decryption window for past recordings.

**Effectiveness against active attackers.** Partial. Same rationale.

**Failure modes.** Rotation requires coordinated OOB re-distribution to
all authorized listeners, which has operational cost. In practice, rotation
is rare. Historical recordings captured before a rotation remain decryptable
with the old code.

**Related identifiers.** `le-audio-broadcast-code`.

---

### broadcast-id-session-refresh — Broadcast_ID rotation at session boundary

**What it controls.** Whether the Broadcaster assigns a new Broadcast_ID
(24-bit random value in the Basic Audio Announcement) when starting a new
broadcast session, versus reusing the same Broadcast_ID across sessions.
A stable Broadcast_ID combined with the Broadcaster's AdvA enables
tracking of a specific Auracast source across sessions
`[ref:bt-core-5-4]` Vol 6 Part B §4.4.2.

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §4.4.2. Broadcast_ID
is defined as a random 24-bit value selected by the Broadcaster.

**Default per spec.** No rotation mandate; may be refreshed at each session.

**Real-world default.** Behavior is implementation-defined. <TODO: locate
a primary source measuring Broadcast_ID stability across sessions in
deployed Auracast devices.>

**Operator-accessible API.** Application-defined. The Broadcaster selects
the Broadcast_ID at BIG creation time; refreshing it requires session
teardown and re-establishment.

**Effectiveness against passive listeners.** Partial. Refreshing Broadcast_ID
at each session reduces long-term trackability of the broadcast source,
assuming the AdvA is also rotated (via RPA).

**Effectiveness against active attackers.** Nominal. The Broadcast_ID is a
session-level identifier; active attackers have other means of identifying
a Broadcaster.

**Failure modes.** If the AdvA is stable (public address) and only the
Broadcast_ID is rotated, the AdvA remains the primary tracking handle.
Both must be rotated for the refresh to be privacy-effective.

**Related identifiers.** `le-audio-broadcast-id`.

---

## Mesh controls

### mesh-key-refresh — NetKey rotation via Key Refresh Procedure

**What it controls.** The Key Refresh Procedure replaces the Network Key
(NetKey) and Application Key (AppKey) across all mesh nodes, changing
the NID prefix visible in the mesh Network PDU header. This is the
primary long-term tracking counter-measure in Bluetooth Mesh: a new
NetKey changes the NID, making past traffic from the old NID unlinkable
to future traffic under the new NID `[ref:bt-core-5-4]` Vol 3 Part S
§3.10.4.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part S §3.10.4 (Key Refresh
Procedure).

**Default per spec.** No rotation schedule mandated; operationally
complex, requiring all nodes to transition through three phases
(Phase 0 → 1 → 2 → 0) in coordinated fashion.

**Real-world default.** Key refresh is rarely performed in deployed mesh
networks. The operational complexity (provisioner must reach all nodes,
phase transitions must complete across potentially large networks) means
that many production deployments have never executed a key refresh.
<TODO: locate a published measurement or survey of key refresh execution
rates in deployed Bluetooth Mesh networks.>

**Operator-accessible API.** Provisioner-initiated via the Bluetooth Mesh
Configuration Client Model. Requires provisioner access and coordination
across all mesh nodes.

**Effectiveness against passive listeners.** Strong when executed: new
NID breaks long-term NID-based tracking. Old traffic archives remain
linkable under the old NID, but future traffic is unlinkable.

**Effectiveness against active attackers.** Strong when executed: an
attacker who has derived traffic patterns under the old NID must start
fresh under the new NID.

**Failure modes.** Complexity means key refresh is rarely executed in
practice, leaving the NID stable indefinitely. Nodes that do not
successfully receive the key refresh transition revert to the old key,
creating a split network with both NIDs active simultaneously.

**Related identifiers.** `mesh-network-id`.

---

### mesh-iv-update-control — IV Update Procedure

**What it controls.** The IV Update Procedure increments the IV Index
(32-bit value broadcast in the Secure Network Beacon), preventing
Sequence Number exhaustion. The IV Index is visible in the Secure Network
Beacon (`[ref:bt-core-5-4]` Vol 3 Part S §3.8.4) and provides a
deployment-age estimate for observers who track it across time.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part S §3.10.5 (IV Update
Procedure). Mandatory minimum: once per 96 weeks. Mandatory maximum: at
most once per 96 hours `[ref:bt-core-5-4]` Vol 3 Part S §3.10.5.

**Default per spec.** IV Update triggered when the Sequence Number
reaches 0x7FFFFF (half-exhaustion) or on operator initiative.

**Real-world default.** Minimum-rate execution is typical in deployed
networks. The IV Index is an append-only counter; it can be used to
infer network age and traffic volume by observers over time.

**Operator-accessible API.** Provisioner-initiated via the Secure Network
Beacon. Node Manager in the Configuration Client Model can initiate
IV Update.

**Effectiveness against passive listeners.** Nominal. IV Update does not
change the NID; it does not provide any unlinkability property. Its
primary function is anti-replay, not privacy.

**Effectiveness against active attackers.** Strong for Sequence Number
exhaustion prevention; Nominal for privacy.

**Failure modes.** Exceeding the 96-hour minimum interval or the 96-week
maximum interval are both specification violations that can be induced by
adversarial node behavior in networks with incomplete provisioning.

**Related identifiers.** `mesh-iv-index`.

---

### mesh-reprovisioning — mesh node address rotation

**What it controls.** Reprovisioning replaces the Unicast Address of a
mesh node by deprovisioning and reprovisioning it. This is the only
mechanism to change the permanently-assigned Unicast Address, which
appears in cleartext in the mesh Network PDU header `[ref:bt-core-5-4]`
Vol 3 Part S §3.4.2.

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part S §5 (Provisioning
protocol).

**Default per spec.** No mandatory reprovisioning schedule.

**Real-world default.** Reprovisioning is an extreme operational measure
(all groups, subscriptions, and application configurations must be
reconfigured). It is essentially never performed in a running deployment
except in response to a security incident.

**Operator-accessible API.** Provisioner-initiated via full node reset and
reprovisioning. Requires physical or over-air access to the Provisioner and
participation of all affected nodes.

**Effectiveness against passive listeners.** Strong when executed: new
Unicast Address is unlinkable to the old address by a passive observer.

**Effectiveness against active attackers.** Strong when executed.

**Failure modes.** Operational impracticality is the primary failure mode:
reprovisioning a large mesh requires significant coordinator effort and
network downtime.

**Related identifiers.** `mesh-unicast-address`.

---

## Host and HCI controls

### hci-access-control — HCI transport access restrictions

**What it controls.** Which processes on the host operating system can
issue HCI commands and read HCI events. Unrestricted HCI access allows
any process to read `HCI_Read_Local_Version_Information` (obtaining the
controller vendor fingerprint), enumerate bonded devices, modify
advertising data, or read incoming advertising reports. Restricting HCI
access to authorized processes is the primary host-side defense against
HCI-level exploits (BlueZ heap overflows in the HCI event handler, as
documented in `[ref:seri2017blueborne]`).

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §5 (HCI layer
overview). Access control is an OS-level mechanism, not defined in
Core 5.4.

**Default per spec.** No access control defined by the Bluetooth
specification.

**Real-world default.** Linux: HCI access requires `CAP_NET_ADMIN` or
`CAP_NET_RAW` capability. Unprivileged processes can use BlueZ D-Bus
APIs but cannot issue raw HCI commands. The BlueZ D-Bus interface itself
has had authorization gaps (BlueBorne `[ref:seri2017blueborne]`).
macOS/iOS: HCI access is restricted to the Bluetooth daemon; apps use
CoreBluetooth only. Windows: HCI access via `bthprops.cpl`; direct HCI
access requires driver-level access.

**Operator-accessible API.** OS-level capability / privilege model.
BlueZ: `bluetoothd` socket permissions and D-Bus policy files.
Linux capability constraints are configured via systemd unit files
(`AmbientCapabilities=`) or AppArmor/SELinux policy.

**Effectiveness against passive listeners.** Partial. HCI access control
prevents local processes from reading HCI advertising reports (which would
allow an unprivileged application to extract the BD_ADDR or LE address of
all nearby devices). It does not affect what is transmitted over the air.

**Effectiveness against active attackers.** Partial. Restricting HCI
access limits the attack surface for HCI-level privilege escalation
(BlueZ `[ref:seri2017blueborne]`, BrakTooth `[ref:garbelini2021braktooth]`
class vulnerabilities).

**Failure modes.** D-Bus APIs expose a significant subset of HCI
functionality without requiring raw HCI access. Authorization gaps in
the D-Bus policy layer (as in CVE-2017-1000251 from BlueZ, part of
BlueThrone `[ref:seri2017blueborne]`) allow unprivileged processes to
trigger kernel-level vulnerabilities through the permissioned interface.

**Related identifiers.** `hci-vendor-fingerprint`, `hci-vendor-specific-events`.

---

### vendor-hci-command-restriction — restrict vendor-specific HCI extensions

**What it controls.** Whether the host allows applications or non-Bluetooth
subsystems to issue HCI commands in OGF 0x3F (Vendor Specific). Vendor-
specific HCI commands expose manufacturer-defined extensions: unlocking
additional RF modes, reading internal controller state, triggering firmware
update sequences, or enabling proprietary privacy modes. The presence and
pattern of OGF 0x3F commands in an HCI trace fingerprints the controller
vendor with high accuracy.

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §5.4.1 (OGF 0x3F
Vendor Specific group).

**Default per spec.** No restriction; vendor-specific commands are
manufacturer-defined and not constrained by Core 5.4.

**Real-world default.** Vendor-specific commands are typically issued only
by the Bluetooth host stack (BlueZ, Windows Bluetooth stack, CoreBluetooth
daemon) during stack initialization and diagnostics. They are not normally
accessible to user applications. However, diagnostic tools (e.g., `hcitool`
with raw HCI access) can issue arbitrary vendor commands.

**Operator-accessible API.** OS capability model (same as
`hci-access-control`): restricting raw HCI access implicitly restricts
vendor-specific command access.

**Effectiveness against passive listeners.** Nominal. Vendor-specific
command restriction is a local-process control; it does not affect RF
emission. Its primary value is in preventing local processes from enabling
non-standard TX modes (increased power, additional advertising sets, custom
addressing schemes) that could expand the RF footprint.

**Effectiveness against active attackers.** Partial. Restricting
OGF 0x3F commands prevents local adversarial processes from using
vendor-specific channels to reconfigure the radio or exfiltrate keys
stored in controller OTP.

**Failure modes.** A Bluetooth daemon compromise (BrakTooth-class kernel
exploits `[ref:garbelini2021braktooth]`, BlueBorne
`[ref:seri2017blueborne]`) may allow an attacker to issue vendor-specific
commands through the daemon's existing privilege, bypassing application-
level restrictions.

**Related identifiers.** `hci-vendor-specific-events`, `hci-vendor-fingerprint`.

---

## Cross-cutting notes

### Pairing / key-size control (KNOB)

The KNOB attack `[ref:antonioli2019knob]` exploits the LMP-layer
encryption key size negotiation in BR/EDR (and the analogous LE key
size negotiation). The `LMP_encryption_key_size_req` PDU carries a
1-byte requested minimum key size; an adversary positioned to intercept
and modify this exchange can negotiate an entropy-reduced key (as low as
1 byte, i.e., 2^8 = 256 possible keys) without alerting the legitimate
devices. There is no HCI command or OS API that operators can use to
mandate a minimum key size above what the controller negotiates —
patching requires firmware-level enforcement of minimum key size ≥ 16
bytes. This is the most significant control gap in the BR/EDR pairing
posture: the control exists in the LMP layer below HCI and is not
operator-accessible without a firmware update `[ref:antonioli2019knob]`.

### BIAS and pairing authentication (BIAS)

The BIAS attack `[ref:antonioli2020bias]` demonstrates that BR/EDR
Secure Connections mutual authentication can be bypassed through a
role-switching maneuver in the authentication phase. An adversary who
knows a target's BD_ADDR can complete a legacy-authenticated connection
without knowing the link key. The relevant operator control is:

1. Enforce LE Secure Connections-only mode at the host level
   (`le-secure-connections-pairing` above).
2. Require MITM protection for all bonds (AuthReq MITM bit = 1).
3. Apply vendor-supplied firmware patches; BIAS was addressed in
   vendor patches in 2020 for most major chipsets `[ref:antonioli2020bias]`.

The operator-accessible API is the pairing configuration in the host
stack; firmware patching is a vendor obligation.

---

## Flags — §03 control-ID mismatches

The following control IDs appear in `identifiers.yaml` but have
terminology that warrants flagging for user review before any corrective
edit is made to §03 or `identifiers.yaml`:

1. **`non-discoverable-mode`** — used in `identifiers.yaml` as an
   emission control distinct from `discoverable-mode-control`. Both
   map to the same HCI command (`HCI_Write_Scan_Enable`). They are
   treated as two separate controls in this section for fidelity to
   `identifiers.yaml`; however, consolidating them into a single control
   with sub-states would reduce redundancy. FLAG — not corrected.

2. **`le-rpa-enable`** — used in `identifiers.yaml` for the RPA
   generation control. The HCI command is actually
   `HCI_LE_Set_Address_Resolution_Enable`, not a dedicated "RPA enable"
   command. The distinction matters because address resolution (which
   enables RPA resolution of peers) and own-RPA generation (which
   requires loading an IRK) are controlled by the same command but are
   conceptually separate. The YAML ID `le-rpa-enable` collapses both.
   FLAG — not corrected.

3. **`hci-set-rpa-timeout`** — the actual HCI command is
   `HCI_LE_Set_Resolvable_Private_Address_Timeout`. The YAML ID is an
   acceptable shorthand but differs from the command name used in the
   spec. FLAG — not corrected; consistent with shorthand used in §03.

4. **`ll-privacy-mode`** — used in `identifiers.yaml`. The actual HCI
   command is `HCI_LE_Set_Privacy_Mode`. The "LL" prefix is a mild
   misnomer since this is a host-issued HCI command, not an LL-layer
   primitive. FLAG — not corrected.

---

## TODO list

1. **Discoverable-mode real-world default citation** — locate a
   peer-reviewed or CVE-anchored population-level measurement of the
   fraction of BR/EDR devices that remain in General Discoverable mode
   indefinitely. Currently asserted as practitioner consensus.

2. **Auto-re-discoverability failure-mode citation** — locate a specific
   documented case of automatic re-discoverability from a major platform
   vendor's security advisory or research paper.

3. **EIR adoption rate** — locate a published measurement of EIR
   adoption rates in deployed BR/EDR device populations.

4. **Hop-sequence predictability as function of channel count** — locate
   a primary source quantifying hop-sequence predictability as a function
   of enabled channel count in LE AFH.

5. **Auracast Broadcast_Code distribution security analysis** — locate a
   published security analysis of Auracast Broadcast_Code distribution
   mechanisms and their vulnerability to capture/replay.

6. **Broadcast_Code rotation practices** — locate a published study or
   security advisory documenting Broadcast_Code rotation practices in
   deployed Auracast implementations.

7. **Broadcast_ID stability measurement** — locate a primary source
   measuring Broadcast_ID stability across sessions in deployed
   Auracast devices.

8. **Mesh key refresh rates** — locate a published measurement or survey
   of key refresh execution rates in deployed Bluetooth Mesh networks.
