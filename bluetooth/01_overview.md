# 1. Overview

## What this protocol is

Bluetooth is a short-range wireless communications standard developed by
Ericsson from 1994 onward and first published as a formal specification in
1999 under the stewardship of the Bluetooth Special Interest Group (SIG)
`[ref:haartsen2000bluetooth]`. The SIG, now comprising more than 37,000
member companies, owns the specification and the interoperability
certification program. The specification in scope for this monograph is
Core 5.4, published 2023-01-31 `[ref:bt-core-5-4]`.

Bluetooth encompasses two air interfaces with distinct PHY/MAC designs that
share a brand name and a governance body but are otherwise independent
radio systems:

- **BR/EDR (Basic Rate / Enhanced Data Rate)** — the original "classic"
  Bluetooth. PHY operates in the 2.4 GHz ISM band (2402–2480 MHz) using
  frequency-hopping spread spectrum (FHSS) across 79 channels at 1 MHz
  spacing. Gross data rates are 1 Mbps (BR) and 2 or 3 Mbps (EDR).
  Connection establishment uses an inquiry/page procedure and requires a
  pairing step for authenticated associations `[ref:bt-core-5-4]`.

- **Bluetooth Low Energy (LE)** — introduced in Core 4.0 (2010) as part of
  the Bluetooth Smart rebranding. PHY uses 40 channels at 2 MHz spacing
  across the same 2.4 GHz ISM band: 3 advertising channels (37, 38, 39 at
  2402, 2426, 2480 MHz) and 37 data channels. Symbol rate is 1 Msym/s (LE
  1M PHY); Core 5.0 added LE 2M (2 Msym/s) and LE Coded (125 kbps and
  500 kbps) PHYs `[ref:bt-core-5-4]`. LE is optimized for devices with
  constrained power budgets; connection intervals can be set to hundreds of
  milliseconds, and devices can spend the majority of their lifetime in a
  low-power sleep state.

LE Audio, introduced in Core 5.2 (2020), extends LE with Isochronous
Channels (CIS for unicast, BIS for broadcast), the LC3 (Low Complexity
Communication Codec) codec, and the
Auracast broadcast audio profile. LE Audio enables hearing-aid
synchronization, multi-stream audio, and large-scale audio broadcast
(Auracast) — all over LE `[ref:bt-core-5-4]`.

A device may implement BR/EDR only, LE only, or both (dual-mode). The two
radios share no air-interface frames; a dual-mode device is two separate
radios behind one HCI stack.

## Where it is deployed

The Bluetooth SIG's 2024 Market Update projects approximately 7 billion
Bluetooth-enabled devices shipped in 2024, rising to an estimated 8 billion
annual shipments by 2028 `[ref:bt-sig-market-2024]`. The market is broadly
distributed across seven application areas:

- **Consumer audio** — wireless headsets, earbuds, hearables, and soundbars
  are the highest-volume category; true wireless stereo (TWS) earbuds drove
  significant growth in LE adoption from 2019 onward
  `[ref:bt-sig-market-2024]`.
- **Smartphones and personal computing** — virtually all smartphones
  shipped since 2012 integrate both BR/EDR and LE; laptops and tablets
  follow a similar trajectory. This category establishes the ambient LE
  advertising density in any urban environment `[ref:bt-sig-market-2024]`.
- **IoT (smart home and commercial building)** — locks, thermostats,
  environmental sensors, asset beacons, and lighting controllers; most use
  LE advertising-only (broadcaster) or Bluetooth Mesh. The SIG projects
  Bluetooth to be the dominant short-range protocol in connected-building
  applications through the forecast period `[ref:bt-sig-market-2024]`.
- **Automotive** — in-vehicle infotainment hands-free profiles (HFP — Hands-Free Profile; A2DP — Advanced Audio Distribution Profile)
  are predominantly BR/EDR; PEPS (passive entry/passive start) keyless
  access systems increasingly use LE, including LE Direction Finding (AoA)
  for centimeter-accurate positioning `[ref:bt-sig-market-2024]`.
- **Medical and health** — continuous glucose monitors (CGM), hearing aids,
  pulse oximeters, and spirometers transfer data via LE GATT profiles.
  Hearing aids have mandated Bluetooth connectivity under several
  regulatory regimes. CGMs in particular emit advertising frames
  continuously while worn `[ref:bt-sig-market-2024]`.
- **Industrial** — asset tracking, forklift-proximity detection, and
  environmental monitoring use LE beacons and Bluetooth Mesh;
  Bluetooth Mesh 1.1 extends the network model to support directed
  forwarding `[ref:bt-sig-market-2024]`.
- **Location services** — direction-finding beacons (AoA/AoD) for indoor
  positioning and crowd-sourced tracking ecosystems (Apple Find-My,
  Samsung Find, Google Find My Device, Tile) depend on continuous LE
  advertising `[ref:bt-sig-market-2024]`.

The density implied by these figures means that in any office building,
hospital, retail floor, or public transit environment, a passive listener
will observe dozens to hundreds of simultaneous Bluetooth emitters.

## Layered stack

The Bluetooth stack is specified in Core 5.4 across six Volumes. The
architecture differs substantially between BR/EDR and LE, though they share
the HCI boundary and the upper host layers.

### BR/EDR stack

```
+------------------------------------------+
|  Profiles (HFP, A2DP, AVRCP, OBEX, ...  |  ← Core 5.4 Vol 4–6; profile specs
+------------------------------------------+
|  RFCOMM / OBEX / SDP                     |  ← Vol 3 Part F/G (RFCOMM, SDP)
+------------------------------------------+
|  L2CAP (Logical Link Control)            |  ← Vol 3 Part A; segmentation,
|                                          |    channel multiplexing
+------------------------------------------+
|  HCI (Host ↔ Controller boundary)       |  ← Vol 2 Part E; command/event/ACL
+------------------------------------------+
|  LMP (Link Manager Protocol)             |  ← Vol 2 Part C; pairing,
|                                          |    encryption key negotiation,
|                                          |    link supervision
+------------------------------------------+
|  Baseband                                |  ← Vol 2 Part B; packet formats,
|                                          |    frequency-hop sequencer,
|                                          |    inquiry/page state machine
+------------------------------------------+
|  PHY (BR/EDR radio)                      |  ← Vol 2 Part A; GFSK (BR),
|                                          |    π/4-DQPSK / 8DPSK (EDR),
|                                          |    2402–2480 MHz, 79 × 1 MHz ch.
+------------------------------------------+
```

**PHY (Vol 2 Part A)** — BR uses Gaussian-filtered FSK at 1 Msym/s; EDR
uses π/4-DQPSK (2 Mbps) and 8DPSK (3 Mbps). Frequency hopping follows a
pseudorandom sequence derived from the BD_ADDR of the master; the hop rate
is nominally 1600 hops/second `[ref:bt-core-5-4]`.

**Baseband (Vol 2 Part B)** — manages the physical channel (piconet), time
slots, inquiry/page state machine, packet types (DM1/DH1/DH3/DH5 for ACL;
HV1/HV2/HV3/EV3 for SCO), and the whitening / CRC subsystems
`[ref:bt-core-5-4]`.

**LMP (Vol 2 Part C)** — controller-to-controller signaling. All
security-critical operations at the BR/EDR level live here: authentication,
encryption key negotiation (`LMP_encryption_key_size_req`, the vector of
the KNOB attack `[ref:antonioli2019knob]`), and role switching. LMP runs
in the controller, below HCI, and is not accessible to the host directly
`[ref:bt-core-5-4]`.

**HCI (Vol 2 Part E)** — the physical interface between the Bluetooth
controller chip and the host processor. Transport can be UART, USB, SDIO, or
SPI. HCI commands, events, and ACL/SCO data pass through here; HCI is the
boundary that matters for host-side software attacks (e.g., BlueZ kernel
vulnerabilities) `[ref:bt-core-5-4]`.

**L2CAP (Vol 3 Part A)** — provides channel multiplexing over the shared
ACL link, basic segmentation/reassembly, and flow control. Protocol
multiplexing uses PSM (Protocol/Service Multiplexer) values registered with
the SIG `[ref:bt-assigned-numbers]`.

**SDP (Vol 3 Part G)** — the BR/EDR service discovery protocol. An
inquiring device connects to the target's SDP server (PSM 0x0001) and
retrieves service records. SDP is connectionless from the application
perspective: the remote can enumerate all available services without
additional authentication, making it a significant capability-disclosure
surface `[ref:bt-core-5-4]`.

**RFCOMM / OBEX (Vol 3 Part F; Vol 6 Part B)** — RFCOMM emulates RS-232
serial over L2CAP (PSM 0x0003), carrying profiles such as HFP (Hands-Free)
and SPP (Serial Port). OBEX (Object Exchange) provides an object-push layer
used by FTP and OPP profiles `[ref:bt-core-5-4]`. AVRCP (Audio/Video
Remote Control Profile), shown in the diagram above, rides L2CAP directly
for media-control signaling between source and sink.

### LE stack

```
+------------------------------------------+
|  GATT Profiles (HRS, BAS, CGM, etc.)    |  ← Core 5.4 Vol 3 Part G; per-SIG
+------------------------------------------+
|  GATT (Generic Attribute Profile)        |  ← Vol 3 Part G; service/char/desc
+------------------------------------------+
|  ATT (Attribute Protocol)                |  ← Vol 3 Part F; read/write
|                                          |    over fixed channel 0x0004
+------------------------------------------+
|  SMP (Security Manager Protocol)         |  ← Vol 3 Part H; LE legacy pairing,
|                                          |    LE Secure Connections (ECDH)
+------------------------------------------+
|  L2CAP (LE channels)                     |  ← Vol 3 Part A; fixed + dynamic
|                                          |    channels (LECB/EATT)
+------------------------------------------+
|  HCI (Host ↔ Controller boundary)       |  ← Vol 2 Part E (shared with BR/EDR)
+------------------------------------------+
|  LL (Link Layer)                         |  ← Vol 6 Part B; state machine,
|                                          |    PDU types, address resolution,
|                                          |    channel map, encryption
+------------------------------------------+
|  PHY (LE radio)                          |  ← Vol 6 Part A; LE 1M / 2M / Coded
|                                          |    2402–2480 MHz, 40 × 2 MHz ch.
+------------------------------------------+
```

**LE PHY (Vol 6 Part A)** — three PHY variants: LE 1M (GFSK, 1 Msym/s, all
devices must support), LE 2M (GFSK, 2 Msym/s, optional, Core 5.0+), and LE
Coded (GFSK with FEC; S=8 yields 125 kbps with 4× sensitivity gain, S=2
yields 500 kbps). LE Coded substantially increases passive detection range
`[ref:bt-core-5-4]`.

**LL (Link Layer, Vol 6 Part B)** — the LE state machine (Standby,
Advertising, Scanning, Initiating, Connection, Synchronization, Isochronous
Broadcasting). The LL manages the advertising PDU types (ADV_IND,
ADV_DIRECT_IND, ADV_NONCONN_IND, SCAN_RSP, and the extended advertising
types introduced in Core 5.0), address filtering (white/resolving lists),
and the session-level encryption engine (AES-CCM with a 128-bit session key
derived from the LTK) `[ref:bt-core-5-4]`.

**SMP (Vol 3 Part H)** — drives pairing and key distribution. LE Legacy
pairing uses a temporary key (TK) derived from a six-digit passkey or OOB
channel; LE Secure Connections (LESC, Core 4.2+) replaces TK with an
Elliptic Curve Diffie-Hellman exchange (P-256), binding against
MITM-capable adversaries when the Numeric Comparison or Passkey Entry
association model is used `[ref:bt-core-5-4]`.

**ATT / GATT (Vol 3 Parts F and G)** — ATT is a simple client/server
request/response protocol using a 16-bit handle space. GATT layers the
service/characteristic/descriptor hierarchy on top of ATT. All
health-profile data (heart rate, glucose, CGM readings) flows as GATT
characteristic notifications `[ref:bt-core-5-4]`.

## Roles in the protocol

### BR/EDR

BR/EDR defines a **piconet** of one Central device (formerly "Master") and
up to seven simultaneously active Peripheral devices (formerly "Slave"),
plus up to 255 parked devices. The Central owns the frequency-hop sequence
and clock reference; all Peripheral transmissions are scheduled relative to
the Central's clock. Role terminology was updated from Master/Slave to
Central/Peripheral in Core 5.3 (2021); the underlying protocol behavior is
unchanged `[ref:bt-core-5-4]`.

The inquiry/page state machine governs discovery. A device in the
**inquiry scan** state responds to `INQUIRY` packets on 32 fixed frequencies;
the inquirer collects BD_ADDR and clock-offset responses, then pages the
target using a page sequence derived from the target's BD_ADDR. A passive
listener observing the 32 inquiry-scan channels can detect and record
BD_ADDR values without initiating any connection `[ref:bt-core-5-4]`.

### LE

LE defines four role pairs `[ref:bt-core-5-4]`:

- **Advertiser / Scanner** — the Advertiser broadcasts advertising PDUs on
  channels 37/38/39; the Scanner listens passively (passive scanning) or
  sends `SCAN_REQ` PDUs to solicit a `SCAN_RSP` (active scanning). An
  advertising-only device (broadcaster) need never establish a connection.
- **Central / Peripheral** — the Central sends `CONNECT_IND` after hearing
  an ADV_IND or ADV_DIRECT_IND; the Peripheral accepts. The Central manages
  the connection event schedule (connInterval, connLatency, supervisionTimeout).
- **Initiator / Advertiser** — the pairing initiator role used during the
  SMP exchange.
- **Synchronizer / Broadcaster** — for Periodic Advertising (PAL) and LE
  Audio BIS streams; the Broadcaster emits isochronous PDUs without a
  connection; Synchronizers listen.

**Typical LE advertising → connection → pairing flow:**

1. Peripheral enables advertising (state: Advertising). ADV_IND PDUs are
   emitted on channels 37, 38, 39 in round-robin, at intervals between
   20 ms and 10.24 s (advertising interval parameter).
2. Central scans (state: Scanning). On receiving ADV_IND, the Central may
   send `SCAN_REQ` to channel 37/38/39 to elicit `SCAN_RSP`. Both frames
   include the Peripheral's BD_ADDR (public or random).
3. Central sends `CONNECT_IND` on the advertising channel; both parties
   transition to the Connection state. Channel map, hop sequence, and
   connection parameters are established.
4. Connection is now a sequence of connection events on data channels,
   hopping per the LL channel map. At this point the air is no longer
   continuously observable on three fixed channels — the connection hops
   across 37 data channels.
5. SMP pairing commences over L2CAP fixed channel 0x0006. If LESC is
   supported, the DHKey Check (f6) exchange authenticates the ECDH shared
   secret. LTK distribution completes bonding; subsequent reconnections
   skip pairing and use the stored LTK `[ref:bt-core-5-4]`.

## Deployment surface relevant to EW

From an EW and passive-collection perspective, Bluetooth presents a
continuously active RF surface even when no user is actively using it.
The following properties define that surface.

### Always-on advertising (LE)

Any LE device in the Advertiser state emits PDUs at its configured
advertising interval on channels 37, 38, and 39 — three fixed, known
frequencies. Beacons, fitness trackers, CGMs, hearing aids, and asset
tags typically advertise indefinitely regardless of whether a Central is
present. A passive SDR or commodity Bluetooth receiver in monitor mode
captures these PDUs without any active engagement `[ref:bt-core-5-4]`.

### Discoverability (BR/EDR)

A BR/EDR device in general-discoverable mode continuously listens on the
32 inquiry-scan frequencies and responds to INQUIRY packets. A device in
limited-discoverable mode does so for 30.72 seconds after a user action.
A non-discoverable device does not respond to inquiries but will respond
to direct page if its BD_ADDR is already known to the initiator
`[ref:bt-core-5-4]`. In practice, many consumer electronics (headsets,
speakers, keyboards) remain in general-discoverable mode indefinitely once
paired.

### Address types and rotation (LE)

LE defines four address types (Core 5.4 Vol 6 Part B §1.3) `[ref:bt-core-5-4]`:

- **Public** — globally unique 48-bit IEEE-assigned address; does not change.
- **Random Static** — set at power-on or per-boot; upper two bits = 11.
  Changes only on reset; effectively persistent across sessions.
- **Random Resolvable Private (RPA)** — upper two bits = 01; resolves to a
  real device only with the Identity Resolving Key (IRK). Rotates on a
  configurable timer; the Core spec recommends no longer than 15 minutes
  (§10.7.2.2) `[ref:bt-core-5-4]`. Becker et al. showed that handset RPA
  rotation can be de-anonymized by correlating advertising payload content,
  timing, and scan-response data across rotation boundaries
  `[ref:becker2019ble]`.
- **Random Non-Resolvable** — upper two bits = 00; opaque to all observers;
  used by privacy-sensitive broadcaster applications.

The address type is transmitted in every advertising PDU. A passive receiver
can classify the address as public or random (and, for random, resolvable vs.
non-resolvable) from the PDU header flags alone.

### TX power and effective detection range

BR/EDR specifies three power classes `[ref:bt-core-5-4]`:

- **Class 1** — maximum 100 mW (20 dBm); specification-limited range up to
  100 m in free space; in practice used in access-point-style devices and
  some laptops.
- **Class 2** — maximum 2.5 mW (4 dBm); nominal 10 m; by far the most
  common in consumer headsets and smartphones.
- **Class 3** — maximum 1 mW (0 dBm); nominal 1–2 m; uncommon in modern
  devices.

LE TX power is not class-based; the LE PHY layers define a maximum of
+20 dBm and a minimum of −20 dBm, with actual power an implementation
choice. LE Coded PHY (S=8) at moderate TX power achieves detection ranges
of several hundred meters with high-sensitivity receivers, substantially
beyond what the nominal 10 m consumer-device figure suggests
`[ref:bt-core-5-4]`.

The practical consequence for passive collection: Class 1 BR/EDR devices and
LE Coded PHY emitters are detectable at building perimeter distances from
typical commodity receivers, while Class 2 and LE 1M emitters require
proximity (10–30 m for reliable frame capture depending on the receiver).

### What a passive listener observes

Without transmitting, a receiver in monitor mode (BR/EDR: park on 32
inquiry-scan frequencies; LE: scan channels 37/38/39 continuously) captures
the following without any active engagement:

- **BD_ADDR / LE address** — 48-bit device address, type flag, and (for RPAs)
  whether resolution is possible with a known IRK.
- **Advertising PDU type** — reveals connection capability, scan-response
  availability, and (for Extended Advertising) secondary PHY choice.
- **AD structures (LE)** — Flags, Complete/Shortened Local Name, TX Power
  Level, Service UUID lists, Manufacturer Specific Data, and any other
  Generic Access Profile (GAP) advertising data types the device includes
  `[ref:bt-assigned-numbers]`. These are the primary identifier surface;
  §03 enumerates each AD type and its privacy implications.
- **RSSI** — from the receiver's perspective; enables proximity estimation
  and geolocation when multiple receivers are coordinated.
- **Advertising interval** — inferred from inter-frame timing; device-class
  discriminator (beacons typically 100–1000 ms; smartphones typically 100–
  500 ms during active advertising).

A passive listener does not, without additional analysis, recover GATT
attribute values, L2CAP payload contents, or LMP negotiation parameters —
those require either an active connection or session-key material.

The identifiers that flow in the clear across the advertising channels, and
their device-fingerprinting utility, are the subject of §03.

## Out of scope

The following areas are explicitly excluded from this monograph:

- **Apple Find-My, Samsung SmartThings Find, Google Find My Device, Tile,
  and Chipolo tracking ecosystems** — these overlay proprietary
  cryptographic and service-level schemes on top of standard LE advertising.
  They are referenced where their use of standard advertising PDUs creates
  an observation surface but are not profiled exhaustively here. Each
  warrants a dedicated ecosystem monograph.

- **Proprietary vendor profiles not published in Core 5.4** — includes
  DJI's vendor-specific advertising payload for drone control-link telemetry
  (covered in the drone-rid monograph) and any other vendor extensions not
  registered with the SIG.

- **Bluetooth-over-cellular and Bluetooth-over-IP bridging** — out-of-band
  transport of Bluetooth profile data over LTE/5G or IP networks is not an
  RF emission concern under this monograph's framing.

- **Bluetooth Mesh 1.1 exhaustive treatment** — Mesh is referenced where
  relevant (e.g., the broadcaster role in BIS streams shares Mesh's
  connectionless posture) but its relay / friendship / provisioning model
  warrants a separate monograph.

- **Hardware-level implementation attacks** (fault injection, side-channel
  against the crypto hardware, JTAG extraction of IRKs) — out of scope for
  an RF-emission and protocol-layer analysis. Physical-layer side channels
  (e.g., power-analysis against a Bluetooth controller chip) are similarly
  excluded.
