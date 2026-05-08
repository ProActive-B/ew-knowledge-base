# 2. Frames

This section catalogs every PDU type a parser needs to handle across both
Bluetooth air interfaces: BR/EDR (Baseband, Vol 2 Part B) and LE (Link
Layer, Vol 6 Part B). The goal is to support parser implementation when
paired with the cited Core 5.4 sections. HCI packet formats are covered in
a final subsection because HCI is where vendor identity and host-side
capability leakage become visible.

Byte-layout diagrams follow the RFC 793 style: 32 bits per row, bit 0 at
the left. Bit widths narrower than one byte are drawn proportionally;
multi-byte fields carry their full bit width across rows as needed.
All Bluetooth fields are little-endian unless a specific sub-field is
noted otherwise `[ref:bt-core-5-4]`.

---

## Frame index

| Frame / PDU | Interface | Layer | Spec reference (Core 5.4) |
|---|---|---|---|
| Access Code | BR/EDR | Baseband | Vol 2 Part B §6.3 |
| Packet Header | BR/EDR | Baseband | Vol 2 Part B §6.4 |
| DM1 / DH1 / DM3 / DH3 / DM5 / DH5 (ACL) | BR/EDR | Baseband | Vol 2 Part B §6.5–6.6 |
| HV1 / HV2 / HV3 (SCO) | BR/EDR | Baseband | Vol 2 Part B §6.7 |
| EV3 / EV4 / EV5 (eSCO) | BR/EDR | Baseband | Vol 2 Part B §6.8 |
| ID packet (Inquiry / Page) | BR/EDR | Baseband | Vol 2 Part B §6.3.1 |
| FHS packet | BR/EDR | Baseband | Vol 2 Part B §6.5.1.4 |
| LE Uncoded PHY framing (1M / 2M) | LE | PHY / LL | Vol 6 Part B §2.1 |
| ADV\_IND | LE | LL | Vol 6 Part B §2.3.1.1 |
| ADV\_DIRECT\_IND | LE | LL | Vol 6 Part B §2.3.1.2 |
| ADV\_NONCONN\_IND | LE | LL | Vol 6 Part B §2.3.1.3 |
| ADV\_SCAN\_IND | LE | LL | Vol 6 Part B §2.3.1.4 |
| SCAN\_REQ | LE | LL | Vol 6 Part B §2.3.2.1 |
| SCAN\_RSP | LE | LL | Vol 6 Part B §2.3.2.2 |
| CONNECT\_IND | LE | LL | Vol 6 Part B §2.3.3.1 |
| LE Data channel PDU (LL Data) | LE | LL | Vol 6 Part B §2.4.1 |
| LE Control PDU (LL\_Control\_PDU) | LE | LL | Vol 6 Part B §2.4.2 |
| ADV\_EXT\_IND | LE | LL | Vol 6 Part B §2.3.1.5 |
| AUX\_ADV\_IND | LE | LL | Vol 6 Part B §2.3.1.6 |
| AUX\_SYNC\_IND | LE | LL | Vol 6 Part B §2.3.1.7 |
| AUX\_CHAIN\_IND | LE | LL | Vol 6 Part B §2.3.1.8 |
| AUX\_CONNECT\_REQ | LE | LL | Vol 6 Part B §2.3.3.2 |
| AUX\_CONNECT\_RSP | LE | LL | Vol 6 Part B §2.3.3.3 |
| LE Coded PHY framing | LE | PHY | Vol 6 Part A §2.2 |
| CIS Data PDU (Isochronous) | LE | LL | Vol 6 Part B §2.6 |
| BIS Data PDU (Isochronous) | LE | LL | Vol 6 Part B §2.7 |
| BIG Control PDU | LE | LL | Vol 6 Part B §2.7.2 |
| L2CAP Basic Frame (B-frame) | Both | L2CAP | Vol 3 Part A §3.1 |
| ATT PDU (Request / Response / Notification) | LE / BR/EDR | ATT | Vol 3 Part F §3.3 |
| SMP Pairing Feature Exchange | LE | SMP | Vol 3 Part H §3.5.1 |
| HCI Command Packet | Both | HCI | Vol 2 Part E §5.4.1 |
| HCI Event Packet | Both | HCI | Vol 2 Part E §5.4.4 |
| HCI ACL Data Packet | Both | HCI | Vol 2 Part E §5.4.2 |

---

## BR/EDR Baseband frames

The BR/EDR baseband (Vol 2 Part B) organizes time into 625 µs slots
`[ref:bt-core-5-4]`. Every packet occupies 1, 3, or 5 slots. The
physical channel is the frequency-hop sequence; the Access Code identifies
the piconet or inquiry channel. A complete baseband packet has three
sections: Access Code, Packet Header, and Payload.

### Access Code — piconet and inquiry channel identifier

**Layer.** Baseband (PHY framing)

**Direction.** Both (transmitted by Central and Peripherals)

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.3

Three Access Code types exist. The Device Access Code (DAC) and Channel
Access Code (CAC) are derived from the piconet master's BD_ADDR lower
address part (LAP); the General Inquiry Access Code (GIAC) and
Limited Inquiry Access Code (LIAC) are fixed constants defined in the
Bluetooth Assigned Numbers `[ref:bt-assigned-numbers]`.

```
 Bit  0                                             71
 +----------+-----------------------------------------+---------+
 | Preamble |        Sync Word (64 bits)              | Trailer |
 | 4 bits   |        (LAP-derived or constant)        | 4 bits  |
 +----------+-----------------------------------------+---------+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| Preamble | 4 | Fixed pattern | `1010` for GIAC; set to match sync-word polarity for DAC/CAC |
| Sync Word | 64 | BCH-derived | Computed from the 24-bit LAP using the BCH(255,240) generator; uniquely identifies the piconet or inquiry channel |
| Trailer | 4 | Fixed pattern | `1010` or `0101` depending on the last bit of the sync word |

**Identifiers exposed.** The Sync Word for a DAC is a deterministic
function of the LAP, which is the lower 24 bits of BD_ADDR. An observer
who captures a piconet's Access Code can reconstruct the LAP and—combined
with the UAP and NAP from an FHS packet or an SDP response—recover the
full BD_ADDR. See §03: BD_ADDR — 48-bit globally unique device address.

**Notes.** The Access Code is not encrypted and appears before the header
on every packet including those within an established encrypted link. A
passive receiver that captures the sync word and knows the frequency-hop
sequence (derivable once BD_ADDR is known) can follow a piconet across
hops.

---

### Packet Header — 18-bit slot descriptor

**Layer.** Baseband

**Direction.** Both

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.4

The BR/EDR Packet Header is 18 bits wide, FEC-protected at a ⅓-rate (the
header is always transmitted at 3× redundancy), producing 54 bits on the
air. Fields are sent LSB first.

```
 Bit 0        2  3          6  7    8    9   10           17
 +------------+-------------+----+----+----+--------------+
 | LT_ADDR    |    TYPE     |FLOW|ARQN|SEQN|     HEC      |
 | 3 bits     |   4 bits    | 1b | 1b | 1b |   8 bits     |
 +------------+-------------+----+----+----+--------------+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| LT\_ADDR | 0–2 | uint3 | Logical Transport Address: 3-bit address of the Peripheral within the piconet (0 = broadcast); up to 7 active Peripherals |
| TYPE | 3–6 | uint4 | Packet type code; maps to DM/DH/HV/EV variants (see TYPE code table below) |
| FLOW | 7 | bit | Flow control: 0 = stop (receiver buffer full), 1 = go |
| ARQN | 8 | bit | Acknowledgment request/response: 1 = previous packet ACKed |
| SEQN | 9 | bit | Sequence bit: alternates 0/1 per L2CAP fragment to detect retransmission |
| HEC | 10–17 | uint8 | Header Error Check: 8-bit CRC over bits 0–9, initialized with UAP |

**TYPE field packet-type binding** `[ref:bt-core-5-4]` (Vol 2 Part B §6.4.1):

| TYPE code | 1-slot | 3-slot | 5-slot |
|---|---|---|---|
| 0b0000 | NULL | — | — |
| 0b0001 | POLL | — | — |
| 0b0010 | FHS | — | — |
| 0b0011 | DM1 (ACL) | — | — |
| 0b0100 | DH1 (ACL) | — | — |
| 0b0101 | HV1 (SCO) | — | — |
| 0b0110 | HV2 (SCO) | — | — |
| 0b0111 | HV3 (SCO) | — | — |
| 0b1000 | DV (ACL+SCO) | — | — |
| 0b1001 | AUX1 | — | — |
| 0b1010 | DM3 (ACL) | — | — |
| 0b1011 | DH3 (ACL) | — | — |
| 0b1110 | DM5 (ACL) | — | — |
| 0b1111 | DH5 (ACL) | — | — |

**Identifiers exposed.** LT_ADDR correlates to a Peripheral's active slot;
combined with the piconet Access Code, it enables per-device tracking within
the piconet. HEC uses the UAP as an initialization value, making it a
checksum that an observer with the UAP can validate.

**Notes.** The header is not payload-encrypted; only the payload section
can be encrypted. An observer who knows the UAP can validate the HEC and
identify header corruption vs. legitimate address-hop transitions. The
SEQN / ARQN fields leak L2CAP-fragment sequencing timing to any observer
who can follow the hop sequence.

---

### ACL data packets — DM and DH variants

**Layer.** Baseband

**Direction.** Both (Central → Peripheral and Peripheral → Central)

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.5

ACL (Asynchronous Connection-Less) packets carry L2CAP traffic. DM variants
apply ⅔-rate FEC on the payload; DH variants send uncoded (higher throughput
at the cost of error resilience). Payload capacity by type:

| Packet | Slots | Max payload (bytes) | FEC on payload |
|---|---|---|---|
| DM1 | 1 | 17 | 2/3 rate |
| DH1 | 1 | 27 | none |
| DM3 | 3 | 121 | 2/3 rate |
| DH3 | 3 | 183 | none |
| DM5 | 5 | 224 | 2/3 rate |
| DH5 | 5 | 339 | none |
| AUX1 | 1 | 29 | none (no CRC) |

The ACL payload for DH/DM packets carries an L2CAP body:

```
 0       7  8      9  10         15  16                        N
 +---------+---------+------------+---------------------------+
 |   LLID  |  FLOW   |   Length   |         Data              |
 |  2 bits | 1 bit   |   5 bits   |    (up to max bytes)      |
 +---------+---------+------------+---------------------------+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| LLID | 0–1 | uint2 | 0b10 = L2CAP start/continue; 0b11 = L2CAP start with no fragmentation; 0b01 = LL control PDU; 0b00 = undefined |
| FLOW | 2 | bit | Acknowledgment flow control |
| Length | 3–9 | uint7 | Number of data bytes following (0–27 for DH1 etc.) |
| Data | 10–N | bytes | L2CAP frame or LL control payload |

**Identifiers exposed.** The ACL payload header is cleartext even on
encrypted links; the LLID field exposes whether the current packet is a
continuation fragment or a start. The Data field carries the L2CAP CID
in its first two bytes when LLID = 0b10 or 0b11 — and the CID (e.g.,
0x0001 for signaling, 0x0004 for ATT) leaks protocol-layer activity even
before the payload is decrypted. See §03: L2CAP CID — protocol-layer
activity indicator.

**Notes.** Payload encryption covers the Data field only; the 9-bit ACL
header is always cleartext. For EDR packets (TYPE codes for 2-EDR and
3-EDR variants, Vol 2 Part B §6.5.2), the modulation changes but the
header format is identical.

---

### SCO packets — HV variants and EV (eSCO) variants

**Layer.** Baseband

**Direction.** Both

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.7–6.8

SCO (Synchronous Connection-Oriented) and eSCO packets carry voice
(telephony, HFP). HV packets are always single-slot; EV packets may be
1, 3, or 5 slots.

| Packet | Payload (bytes) | FEC | Notes |
|---|---|---|---|
| HV1 | 10 | 1/3 rate | Most robust; carries 64 kbps CVSD |
| HV2 | 20 | 2/3 rate | |
| HV3 | 30 | none | Least protected; most efficient |
| EV3 | 30 | 2/3 rate | eSCO retransmittable |
| EV4 | 120 | 2/3 rate | |
| EV5 | 180 | none | |

**Notes.** SCO/eSCO payload is encrypted under the same E0 stream cipher
used for ACL traffic when link-level encryption is active. The TYPE field
in the header (HV1=0b0101, HV2=0b0110, HV3=0b0111) identifies the voice
packet class in the clear. An observer tracking a piconet can detect the
transition from data to voice mode from the TYPE field alone.

---

### ID packet — inquiry and page state machine

**Layer.** Baseband

**Direction.** Inquiring device → all; Paging device → target

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.3.1

The ID packet consists of only the Access Code; there is no Packet Header
and no Payload. It is used in two situations:

1. **Inquiry:** The inquiring device transmits the GIAC (or LIAC) Access
   Code on 32 inquiry-scan frequencies. Devices in inquiry-scan mode
   respond with FHS packets.
2. **Page:** The paging device transmits the DAC (target BD_ADDR-derived)
   Access Code on page frequencies. The target responds with another DAC
   ID packet.

```
 Bit 0                                            71
 +----------+-----------------------------------------+---------+
 | Preamble |              Sync Word                  | Trailer |
 | 4 bits   |        GIAC / LIAC / DAC (64 bits)      | 4 bits  |
 +----------+-----------------------------------------+---------+
```

**Identifiers exposed.** A passive observer on the 32 inquiry-scan
frequencies who captures a DAC (as distinct from the fixed GIAC) can
reconstruct the LAP of the device being paged. This identifies a pairing
attempt toward a specific BD_ADDR without the devices needing to be in
proximity to the observer.

---

### FHS packet — frequency-hop synchronization and BD_ADDR disclosure

**Layer.** Baseband

**Direction.** Responder → Inquirer (in response to inquiry)

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part B §6.5.1.4

The FHS packet is the inquiry response. It carries the responding device's
BD_ADDR, class-of-device, clock offset, and page-scan mode. The payload is
always encrypted — but the FHS is never encrypted (it is transmitted
before any key material exists) `[ref:bt-core-5-4]`.

```
 0          1          2          3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     Parity bits (34 bits)                               |     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   LAP (24 bits)                        | EIR| SR |  Reserved |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   UAP (8 bits) |  NAP (16 bits)                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   Class of Device (24 bits)                                   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   CLK27–2 (26-bit clock)    |  Page Scan Mode |  Reserved     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| Parity bits | 34 | Error-detect | LAP-derived; used by receiver to correlate to the inquiry channel |
| LAP | 24 | uint24 | Lower Address Part of BD_ADDR (OUI-device portion) |
| EIR | 1 | bit | Extended Inquiry Response supported flag |
| SR | 2 | uint2 | Scan Repetition mode (R0/R1/R2) |
| UAP | 8 | uint8 | Upper Address Part of BD_ADDR (OUI upper byte) |
| NAP | 16 | uint16 | Non-significant Address Part of BD_ADDR (OUI upper two bytes) |
| Class of Device | 24 | bitfield | Major Device Class, Minor Device Class, Service Class bitmask |
| CLK27–2 | 26 | uint26 | Bits 27–2 of the responding device's native clock |
| Page Scan Mode | 2 | uint2 | Page scan interval mode (mandatory/optional variants) |

**Identifiers exposed.** The FHS packet is the most information-dense
single-packet disclosure in BR/EDR: it exposes the full 48-bit BD_ADDR
(LAP + UAP + NAP), the Class of Device (which encodes device type and
service set), and the clock offset (which can be used to re-identify the
device in future encounters). See §03: BD_ADDR, Class of Device, Clock
offset — three independent persistent identifiers.

---

## LE Link Layer frames

The LE Link Layer (Vol 6 Part B) defines two classes of PDU: advertising
channel PDUs (transmitted on channels 37, 38, 39) and data channel PDUs
(transmitted on the 37 data channels). Extended advertising PDUs
(Core 5.0+) and isochronous PDUs (Core 5.2+) are additional classes.

### LE Uncoded PHY framing — common packet structure

**Layer.** PHY / LL boundary

**Direction.** Both

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.1

Every LE 1M and LE 2M packet has the following structure on the air:

```
 +-------------+--------------------+--------------------+----------+
 |  Preamble   |   Access Address   |       PDU          |   CRC    |
 | 1 byte (1M) |     4 bytes        |  2–257 bytes       | 3 bytes  |
 | 2 bytes (2M)|                    |                    |          |
 +-------------+--------------------+--------------------+----------+
```

| Field | Size | Description |
|---|---|---|
| Preamble | 1 byte (LE 1M) or 2 bytes (LE 2M) | Alternating bit pattern for clock recovery; value depends on first bit of Access Address |
| Access Address | 4 bytes | `0x8E89BED6` for advertising channel PDUs (fixed constant); a randomly chosen 32-bit value for data channel PDUs, established in CONNECT\_IND |
| PDU | 2–257 bytes | See per-type subsections below |
| CRC | 3 bytes | 24-bit CRC using the polynomial x^24 + x^10 + x^9 + x^6 + x^4 + x^3 + x + 1; initialized with a known value on advertising channels, with a session-specific value on data channels |

**Identifiers exposed.** The advertising channel Access Address `0x8E89BED6`
is a fixed constant; its presence identifies any packet as an LE advertising
packet regardless of PHY. The data channel Access Address is session-specific
and is exposed in cleartext in CONNECT\_IND — see §03: LE Access Address —
session pseudonym.

---

### ADV\_IND — connectable undirected advertising

**Layer.** LL (advertising channel)

**Direction.** Advertiser → all

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.1

ADV_IND is the standard advertising PDU for a connectable, scannable
Peripheral. It is observable on all three advertising channels (37, 38, 39).

```
 0       1  2      7  8                 15  16                  N
 +--+--+--+--+------+-+-+----------------+---+------------------+
 |PDU|Ch|Tx|Rx|     |0| |    Length      |   |     AdvData      |
 |Typ|Sl|Ad|Ad|RFU  | |RFU   6 bits     |AdvA (6 bytes)        |
 | 4b| 1| 1| 1|  2b |1|  1b |            |                      |
 +--+--+--+--+------+-+-+----------------+---+------------------+
```

The PDU body (within the outer LE packet) has a 2-byte header followed by
the payload:

```
 0               7  8              15
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |PDU Type (4b)|ChSel|TxAdd|RxAdd| ← Byte 0–1: Header
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 | Length (6 bits)   | RFU (2b) | ← Byte 2 (in some interpretations
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+    combined as bits 8–15 of header)
 |         AdvA (6 bytes)        | ← Advertiser Address
 |                               |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |      AdvData (0–31 bytes)     | ← AD structures
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| PDU Type | 0–3 | uint4 | `0b0000` = ADV\_IND |
| ChSel | 5 | bit | Channel Selection Algorithm #2 supported (Core 5.0+) |
| TxAdd | 6 | bit | Advertiser address type: 0 = public, 1 = random |
| RxAdd | 7 | bit | Initiator address type (unused in ADV\_IND; set to 0) |
| Length | 8–13 | uint6 | Total payload length in bytes (6 + AdvData length; max 37) |
| AdvA | 16–63 | uint48 | Advertiser Address (public or random; see §03) |
| AdvData | 64–N | bytes | AD structure sequence (GAP data types; max 31 bytes) |

**AdvData structure (AD type/length/value triplets)** `[ref:bt-core-5-4]`
(Vol 3 Part C §11) `[ref:bt-assigned-numbers]`:

```
 +----------+-----------+---------------------------------+
 |  Length  |   Type    |            Value                |
 |  1 byte  |  1 byte   |   (Length - 1) bytes           |
 +----------+-----------+---------------------------------+
```

Common AD types: `0x01` = Flags, `0x02`/`0x03` = Incomplete/Complete UUID16
list, `0x08`/`0x09` = Shortened/Complete Local Name, `0x0A` = TX Power Level,
`0xFF` = Manufacturer Specific Data (first two bytes = Company Identifier from
`[ref:bt-assigned-numbers]`).

**Identifiers exposed.** AdvA (public or random-static address), Local Name
(AD type `0x09`), Manufacturer Specific Data Company ID (16-bit, maps to OUI
vendor), Service UUIDs. All appear in cleartext before any pairing. See §03:
AdvA, Local Name, Company ID.

**Notes.** Maximum AdvData payload is 31 bytes. Anything requiring more data
uses Extended Advertising (ADV\_EXT\_IND + AUX\_ADV\_IND chain). The TxAdd
flag alone cannot confirm address rotation — a random-static address (TxAdd=1)
does not rotate without implementation-level support.

---

### ADV\_DIRECT\_IND — connectable directed advertising

**Layer.** LL (advertising channel)

**Direction.** Advertiser → specific Initiator

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.2

ADV_DIRECT_IND targets a specific Central and contains both the Advertiser
and the Initiator addresses. No AdvData is carried.

| Field | Bits | Type | Description |
|---|---|---|---|
| PDU Type | 0–3 | uint4 | `0b0001` = ADV\_DIRECT\_IND |
| TxAdd | 6 | bit | Advertiser address type |
| RxAdd | 7 | bit | Initiator address type |
| Length | 8–13 | uint6 | Fixed at 12 (AdvA + TargetA) |
| AdvA | 16–63 | uint48 | Advertiser Address |
| TargetA | 64–111 | uint48 | Target Initiator Address |

**Identifiers exposed.** Both AdvA and TargetA appear in cleartext. TargetA
is the Central's address — if public, it identifies the Central device to any
observer. If TargetA is an RPA, the observer knows a bond exists between AdvA
and some device whose IRK resolves TargetA. See §03: TargetA — bonded-peer
address disclosure.

---

### ADV\_NONCONN\_IND and ADV\_SCAN\_IND

**Layer.** LL (advertising channel)

**Direction.** Advertiser → all

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.3–2.3.1.4

ADV_NONCONN_IND (PDU Type `0b0010`) is a non-connectable, non-scannable
broadcaster packet. It has the same format as ADV\_IND (AdvA + AdvData)
but rejects CONNECT\_IND and SCAN\_REQ responses. Used by beacons and
iBeacon/Eddystone emitters.

ADV_SCAN_IND (PDU Type `0b0110`) is scannable but non-connectable. Carries
AdvA + AdvData; responds to SCAN\_REQ with SCAN\_RSP.

Both have the same field layout as ADV\_IND without the connection-
acceptance semantic. Identifiers exposed are identical: AdvA and AdvData.

---

### SCAN\_REQ and SCAN\_RSP — active scan exchange

**Layer.** LL (advertising channel)

**Direction.** SCAN\_REQ: Scanner → Advertiser; SCAN\_RSP: Advertiser → Scanner

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.2.1–2.3.2.2

SCAN_REQ is sent by an active scanner to solicit additional data from a
scannable Advertiser. It carries the Scanner's own address (ScanA), which
leaks the Scanner's address to any observer on the advertising channel.

| Field | Bits | Type | Description |
|---|---|---|---|
| PDU Type | 0–3 | uint4 | `0b0011` = SCAN\_REQ |
| TxAdd | 6 | bit | Scanner address type |
| RxAdd | 7 | bit | Advertiser address type |
| Length | 8–13 | uint6 | Fixed at 12 |
| ScanA | 16–63 | uint48 | Scanner Address |
| AdvA | 64–111 | uint48 | Advertiser Address being scanned |

SCAN_RSP has the same header plus up to 31 bytes of ScanRspData (same
AD-structure format as AdvData). This is the second slot for advertising
payload; together with AdvData it provides 62 bytes of AD-structure space.

**Identifiers exposed.** ScanA discloses the active scanner's address in
cleartext to all observers on the advertising channel. Combined with AdvA,
the pair forms a witnessed proximity assertion: scanner X was in range of
advertiser Y at timestamp T. See §03: ScanA — active-scanner address
disclosure.

---

### CONNECT\_IND — connection initiation

**Layer.** LL (advertising channel)

**Direction.** Initiator → Advertiser

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.1

CONNECT_IND is transmitted on the advertising channel and establishes all
session parameters. After it is sent, both parties leave the advertising
channel and move to data-channel hopping. No response is sent on the
advertising channel.

```
 0       7  8      15  16     63  64    111
 +--------+----------+---------+---------+
 | Header | Length   |  InitA  |  AdvA   |  ← 22 bytes header+addresses
 +--------+----------+---------+---------+
 |           LLData (22 bytes)           |  ← connection parameters
 +---------------------------------------+
```

LLData fields within CONNECT_IND `[ref:bt-core-5-4]` (Vol 6 Part B §2.3.3.1):

| Field | Bytes | Description |
|---|---|---|
| AA | 4 | Access Address to use on data channels (randomly chosen by Initiator) |
| CRCInit | 3 | CRC initialization value for data channel |
| WinSize | 1 | Transmit window size in 1.25 ms units |
| WinOffset | 2 | Transmit window offset in 1.25 ms units |
| Interval | 2 | Connection interval in 1.25 ms units |
| Latency | 2 | Peripheral latency (number of events the Peripheral may skip) |
| Timeout | 2 | Supervision timeout in 10 ms units |
| ChM | 5 | Channel map bitmask (37 data channels) |
| Hop | 1 (lower 5 bits) | Hop increment for channel selection algorithm #1 |
| SCA | 1 (upper 3 bits) | Sleep clock accuracy class |

**Identifiers exposed.** InitA (Initiator address) and AdvA (Advertiser
address) appear in cleartext. The Access Address (AA) becomes the session
pseudonym — it is not secret but is a stable identifier for the connection
session visible to any observer on the data channels. CRCInit also leaks;
without the session key it is not sufficient to decrypt, but it is an
additional distinguishing value. See §03: InitA, AdvA (in CONNECT context),
AA (session pseudonym).

---

### LE Data channel PDU — connected-state framing

**Layer.** LL (data channel)

**Direction.** Both

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.4.1

After connection establishment, all traffic moves to the 37 data channels
using the session Access Address and hop sequence. The data PDU header is:

```
 0   1  2  3  4  5  6  7  8            15
 +---+--+--+--+--+--+--+---+------------+
 |LLID|NESN|SN|MD|RFU|CP |   Length     |
 | 2b | 1b |1b|1b| 3b| 1b|   8 bits     |
 +---+--+--+--+--+--+--+---+------------+
 |        Payload (0–251 bytes)          |
 +---------------------------------------+
 |  MIC (4 bytes, if encrypted)          |
 +---------------------------------------+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| LLID | 0–1 | uint2 | 0b01 = LL Control PDU; 0b10 = L2CAP data continuation; 0b11 = L2CAP data start (or complete) |
| NESN | 2 | bit | Next Expected Sequence Number: ACK indicator |
| SN | 3 | bit | Sequence Number: alternating-bit ARQ |
| MD | 4 | bit | More Data: another packet pending from this device |
| RFU | 5–7 | bits | Reserved |
| CP | 8 | bit | CTEPresent: indicates a Constant Tone Extension follows (Direction Finding) |
| Length | 9–15 | uint7 (or extended) | Payload length in bytes (if CP=1, also encodes CTE time) |
| Payload | — | bytes | L2CAP frame or LL Control PDU content |
| MIC | — | 4 bytes | Message Integrity Check (AES-CCM); present only when link is encrypted |

**Notes.** The MIC is computed over the PDU header and payload using
AES-CCM with the session key (derived from the LTK) `[ref:bt-core-5-4]`
(Vol 6 Part E §1). The LLID field is always cleartext. An observer can
determine whether a packet is an LL Control PDU (LLID=01) vs. an L2CAP
fragment (LLID=10/11) without the session key.

When the link is encrypted, the Payload is ciphertext. Without the LTK
(the long-term key established during pairing), an observer cannot
recover L2CAP content. See §05 for attacks that target key establishment.

---

### LL Control PDU — link-layer signaling

**Layer.** LL (data channel)

**Direction.** Both

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.4.2

When LLID = 0b01, the payload is an LL Control PDU consisting of a 1-byte
opcode and opcode-specific CtrData. Control PDUs are always encrypted when
link-level encryption is active.

Selected opcodes relevant to security posture:

| Opcode | Name | Notes |
|---|---|---|
| 0x03 | LL\_ENC\_REQ | Encryption request; CtrData contains RAND (8 bytes) and EDIV (2 bytes) for LTK lookup |
| 0x04 | LL\_ENC\_RSP | Encryption response; CtrData contains SKD\_s and IV\_s |
| 0x05 | LL\_START\_ENC\_REQ | Triggers encryption start |
| 0x09 | LL\_FEATURE\_REQ | Supported features bitmask request |
| 0x0A | LL\_FEATURE\_RSP | Supported features bitmask response (leaks capability set) |
| 0x0B | LL\_PAUSE\_ENC\_REQ | Requests temporary encryption suspension |
| 0x0F | LL\_VERSION\_IND | LL version, company ID (2 bytes), subversion (2 bytes) — leaks vendor identity |
| 0x12 | LL\_SLAVE\_FEATURE\_REQ | Peripheral-to-Central feature request |
| 0x14 | LL\_PHY\_REQ | PHY preference negotiation |
| 0x1C | LL\_CIS\_REQ | CIS (Connected Isochronous Stream) establishment |

**Identifiers exposed.** LL\_VERSION\_IND (opcode 0x0F) carries a Company
Identifier — the same 16-bit value used in Manufacturer Specific Data
advertising — and a subversion number. Together these can fingerprint the
controller chipset. This PDU is exchanged during connection setup and is
visible to any observer who can follow the data-channel hop sequence.
See §03: LL Company Identifier — controller vendor fingerprint.

---

## Extended Advertising PDUs (Core 5.0+)

Extended Advertising replaces the single 31-byte AdvData limit with a
chain of secondary PDUs that can carry up to 1650 bytes of advertising
data `[ref:bt-core-5-4]` (Vol 6 Part B §2.3.4).

### ADV\_EXT\_IND — primary channel extended advertising indicator

**Layer.** LL (advertising channel 37/38/39)

**Direction.** Advertiser → all

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.5

ADV_EXT_IND carries only the Extended Advertising Header; it points to
a secondary channel PDU (AUX_ADV_IND) via the AuxPtr field. It does not
carry AdvA or AdvData directly in most configurations — those move to the
secondary channel.

**Common Extended Advertising Header (CEAH)** — present in ADV\_EXT\_IND,
AUX\_ADV\_IND, AUX\_SYNC\_IND, AUX\_CHAIN\_IND:

```
 0           7  8          15  16         23  24         31
 +-----------+------------+---------------+------------+
 | ExtHdrLen | AdvMode(2b)| Extended Hdr  |  ...       |
 |  (6 bits) |  RFU(6b)   | Flags (1 byte)|            |
 +-----------+------------+---------------+------------+
 | [AdvA present?   6 bytes]                           |
 | [TargetA present? 6 bytes]                          |
 | [CTEInfo present? 1 byte]                           |
 | [AdvDataInfo present? 2 bytes: SID (4b)+DID (12b)]  |
 | [AuxPtr present?  3 bytes: channel+CA+OffsetUnits+  |
 |                            AuxOffset+AuxPHY]        |
 | [SyncInfo present? 18 bytes: periodic adv params]   |
 | [TxPower present? 1 byte]                           |
 | [ACAD present?  variable additional controller data]|
 | [AdvData present? remainder]                        |
 +-----------+------------+---------------+------------+
```

| Field | Bits | Description |
|---|---|---|
| ExtHdrLen | 6 | Length of the extended header in bytes |
| AdvMode | 2 | Connectable (bit 0) and Scannable (bit 1) flags |
| Extended Header Flags | 8 | Bitmask: bit0=AdvA, bit1=TargetA, bit2=CTEInfo, bit3=AdvDataInfo, bit4=AuxPtr, bit5=SyncInfo, bit6=TxPower |
| AdvA | 48 (optional) | Advertiser Address (present if flag set) |
| TargetA | 48 (optional) | Target address for directed advertising |
| CTEInfo | 8 (optional) | Constant Tone Extension: type (AoA/AoD) and length |
| AdvDataInfo | 16 (optional) | Advertising Data ID (DID, 12b) + Set ID (SID, 4b); allows Scanners to detect unchanged data |
| AuxPtr | 24 (optional) | Secondary channel pointer: channel index (6b) + clock accuracy (1b) + offset units (1b) + aux offset (13b) + secondary PHY (3b) |
| SyncInfo | 144 (optional) | Periodic advertising sync parameters |
| TxPower | 8 (optional) | TX power level in dBm |
| ACAD | variable | Additional Controller Advertising Data |
| AdvData | variable | Extended advertising data payload |

**Identifiers exposed.** When AdvA is present, it is the same 48-bit address
as in legacy advertising. The SID field (part of AdvDataInfo) is a 4-bit
advertiser-set identifier assigned by the Host; combined with AdvA, it
identifies a specific advertising set from a device, enabling more granular
tracking. See §03: AdvDataInfo SID — advertising-set discriminator.

---

### AUX\_ADV\_IND, AUX\_SYNC\_IND, AUX\_CHAIN\_IND

**Layer.** LL (secondary / data channel)

**Direction.** Advertiser → all

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.1.6–2.3.1.8

These three PDU types carry the extended advertising payload chain on
secondary channels (not the three primary advertising channels). They all
use the CEAH format described above.

- **AUX\_ADV\_IND** (secondary channel equivalent of ADV\_IND): carries
  AdvA, optional TargetA, and AdvData. May itself contain AuxPtr pointing
  to AUX\_CHAIN\_IND for further chaining.
- **AUX\_SYNC\_IND** (periodic advertising packet): transmitted on the
  periodic advertising schedule established by SyncInfo in ADV\_EXT\_IND.
  Carries AdvData without AdvA (the sync handle provides continuity).
  Used for Auracast broadcast audio metadata and other periodic data.
- **AUX\_CHAIN\_IND**: continuation of an advertising data chain started
  by AUX\_ADV\_IND or AUX\_SYNC\_IND. Contains only ACAD and/or AdvData;
  no AdvA, no AuxPtr (unless further chaining is needed).

**Notes.** The secondary channel is not one of the three fixed advertising
channels. The AuxPtr in ADV\_EXT\_IND specifies the secondary channel index
and PHY. A passive receiver must tune to the indicated secondary channel
to capture the full payload. This is a meaningful collection challenge:
passive scanning tools that only monitor channels 37/38/39 will capture
ADV\_EXT\_IND but miss AdvA and AdvData when they are moved to the
secondary channel.

---

### AUX\_CONNECT\_REQ and AUX\_CONNECT\_RSP

**Layer.** LL (secondary channel)

**Direction.** AUX\_CONNECT\_REQ: Initiator → Advertiser; AUX\_CONNECT\_RSP: Advertiser → Initiator

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.3.3.2–2.3.3.3

These replace CONNECT\_IND for extended connectable advertising. The LLData
fields are identical to CONNECT\_IND. AUX\_CONNECT\_RSP confirms acceptance
and may carry AdvA (if not included in AUX\_ADV\_IND).

---

## LE Coded PHY framing

**Layer.** PHY

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part A §2.2

LE Coded PHY (Core 5.0+) wraps the standard LE packet in additional
physical-layer symbols that provide forward error correction `[ref:bt-core-5-4]`.
The coding factor S determines the FEC rate: S=8 provides 125 kbps
(8× symbol expansion), S=2 provides 500 kbps. Both are GFSK.

```
 +----------+---------+-----------+-----------+-----------+----------+
 |Preamble  |AccessAdr| CI symbol | TERM1(3b) | Coded PDU | TERM2(3b)|
 |(10 sym,  |(S=8,128 | 2 symbols | 3 symbols | (S=2 or   | 3 symbols|
 | uncoded) | symbols)|           |(rate confirm)|   S=8)  |          |
 +----------+---------+-----------+-----------+-----------+----------+
```

| Field | Description |
|---|---|
| Preamble | 10 uncoded symbols; fixed pattern `0101010101` for LE Coded |
| Access Address | 128 symbols (32 bits at S=8, always coded at FEC S=8 rate) |
| CI | Coding Indicator: `00` = S=8 (125 kbps), `01` = S=2 (500 kbps) for the PDU body |
| TERM1 | 3 coded bits terminating the rate-confirmation region |
| Coded PDU | PDU body at the rate indicated by CI; same internal format as Uncoded PHY PDU |
| TERM2 | 3 coded bits terminating the CRC region |

**Notes.** The preamble and Access Address are always at S=8 regardless of
CI. This means a receiver must be able to decode S=8 to determine CI before
it can select the appropriate decoder for the PDU body. LE Coded PHY
significantly extends passive detection range — S=8 at moderate TX power
is detectable at several hundred meters with high-sensitivity receivers
`[ref:bt-core-5-4]`. This directly expands the passive collection footprint
beyond the nominal "10 m" consumer Bluetooth range assumed in many threat
models.

---

## Isochronous PDU framing (LE Audio, Core 5.2+)

**Layer.** LL (data channel / BIG channel)

**Spec reference.** `[ref:bt-core-5-4]` Vol 6 Part B §2.6–2.7

LE Audio introduces two isochronous transport modes: CIS (Connected
Isochronous Streams, unicast) and BIS (Broadcast Isochronous Streams,
connectionless Auracast). Both add new PDU types at the LL.

### CIS Data PDU

CIS carries audio over an established connection. The CIS PDU header
extends the standard data PDU header `[ref:bt-core-5-4]` (Vol 6 Part B §2.6):

| Field | Bits | Description |
|---|---|---|
| LLID | 2 | Fixed `0b10` for CIS |
| NESN | 1 | Next Expected Sequence Number |
| SN | 1 | Sequence Number |
| NPI | 1 | Null PDU Indicator (1 = no data, padding only) |
| RFU | 3 | Reserved |
| Length | 8 | Payload length |
| Payload | variable | LC3 audio frame(s) or ISO SDU |
| MIC | 32 bits | AES-CCM MIC (when encryption is active) |

### BIS Data PDU

BIS is connectionless broadcast — no pairing, no session key negotiation,
no Access Address negotiation. The Broadcaster emits BIS PDUs on a fixed
BIG (Broadcast Isochronous Group) channel map established in the
BIG\_Create parameters and announced via the SyncInfo field in
AUX\_SYNC\_IND `[ref:bt-core-5-4]` (Vol 6 Part B §2.7):

| Field | Bits | Description |
|---|---|---|
| LLID | 2 | Fixed `0b10` for BIS data |
| CSSN | 3 | Control Subevent Sequence Number |
| CSTF | 1 | Control Subevent Transmission Flag |
| RFU | 2 | Reserved |
| Length | 8 | Payload length |
| Payload | variable | LC3 audio frame(s) or ISO SDU |
| MIC | 32 bits (optional) | Present only when Broadcast_Code encryption is configured |

**Notes.** BIS can optionally encrypt with a Broadcast_Code (a 16-byte
pre-shared key distributed out-of-band). Without Broadcast_Code, BIS audio
is transmitted in the clear — any LE 5.2-capable receiver on the announced
channel map can decode the audio stream. Auracast public-audio deployments
are explicitly designed to be receivable by any listener, so cleartext BIS
is the intended posture for that use case `[ref:bt-core-5-4]`.

### BIG Control PDU

The BIG Control PDU is transmitted in BIG control subevents to coordinate
BIS Synchronizers `[ref:bt-core-5-4]` (Vol 6 Part B §2.7.2):

| Field | Bytes | Description |
|---|---|---|
| BIG\_Control\_Opcode | 1 | 0x00 = BIG\_CHANNEL\_MAP\_IND; 0x01 = BIG\_TERMINATE\_IND |
| CtrData | variable | Opcode-specific parameters |
| MIC | 4 | AES-CCM MIC |

---

## Host-side protocol framing (brief coverage)

The frames below are not over-the-air; they cross the HCI transport
(USB, UART, SDIO, SPI) between the host processor and the controller
chip. They are relevant from an EW perspective because: (a) USB sniffing
or kernel memory access exposes them; (b) several HCI commands leak device
identity and vendor information before any RF frame is emitted; (c)
vendor-specific HCI events are the primary channel for controller
firmware extensions.

### L2CAP Basic Frame (B-frame)

**Layer.** L2CAP (host side; delivered via HCI ACL)

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part A §3.1

```
 0               7  8              15  16             31
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |         Length (16 bits)         |         Channel ID          |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                     Information Payload                        |
 |                       (Length bytes)                           |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Field | Bits | Description |
|---|---|---|
| Length | 16 | Byte length of the Information Payload (excludes this 4-byte header) |
| Channel ID | 16 | Fixed channels: 0x0001 = L2CAP Signaling (BR/EDR), 0x0004 = ATT, 0x0005 = LE Signaling, 0x0006 = SMP; dynamic PSM channels assigned above 0x0040 |

The CID is cleartext in the HCI ACL data header and is observable by any
process with HCI-level access (e.g., a BlueZ socket at privilege level
`CAP_NET_RAW`). It reveals the protocol in use (ATT vs. SMP vs. RFCOMM)
without decrypting the payload.

### ATT PDU — Attribute Protocol request/response

**Layer.** ATT (host side, over L2CAP CID 0x0004)

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part F §3.3

All ATT PDUs share a 1-byte opcode header. The opcode encodes the PDU type
and two flags: Authentication Signature (bit 7) and Command (bit 6).

```
 +------------+-------------------------------------+
 | Opcode (1B)|   Attribute Parameters (variable)   |
 +------------+-------------------------------------+
```

Selected opcodes: `0x01` = Error Response, `0x02` = MTU Request, `0x03` =
MTU Response, `0x08` = Read By Type Request (used for GATT service
discovery), `0x0A` = Read Request, `0x0B` = Read Response, `0x1B` = Handle
Value Notification, `0x1D` = Handle Value Indication.

GATT service discovery (Read By Type Request with type UUID `0x2800` =
Primary Service) can enumerate all services on a peer without
authentication unless the server explicitly requires it. This is the
mechanism by which a rogue scanner enumerates connected-device capabilities.

### SMP Pairing Feature Exchange

**Layer.** SMP (host side, over L2CAP CID 0x0006)

**Spec reference.** `[ref:bt-core-5-4]` Vol 3 Part H §3.5.1

The Pairing Request (code `0x01`) and Pairing Response (code `0x02`) carry
the pairing capabilities of each device. These PDUs are cleartext — they
are exchanged before any key material exists:

```
 +--------+--------+--------+--------+--------+--------+--------+
 | Code   |IOCap   |OOBData |AuthReq |MaxKeyS |InitKeyD|RespKeyD|
 | 1 byte | 1 byte | 1 byte | 1 byte | 1 byte | 1 byte | 1 byte |
 +--------+--------+--------+--------+--------+--------+--------+
```

| Field | Bytes | Description |
|---|---|---|
| Code | 1 | 0x01 = Pairing Request; 0x02 = Pairing Response |
| IO Capability | 1 | 0x00=DisplayOnly, 0x01=DisplayYesNo, 0x02=KeyboardOnly, 0x03=NoInputNoOutput, 0x04=KeyboardDisplay |
| OOB Data Flag | 1 | 0x00=No OOB, 0x01=OOB present |
| AuthReq | 1 | Bitmask: Bonding flags (bits 0–1), MITM (bit 2), SC (bit 3), KeyPress (bit 4), CT2 (bit 5) |
| Max Encryption Key Size | 1 | 7–16 bytes; a value below 16 may indicate a key-size downgrade posture |
| Initiator Key Distribution | 1 | Bitmask: EncKey, IdKey, SignKey, LinkKey |
| Responder Key Distribution | 1 | Bitmask: same fields for the responder |

**Identifiers exposed.** IO Capability, SC flag (Secure Connections
support), MITM requirement, and key distribution flags are all visible in
the clear. NoInputNoOutput devices with MITM=0 are susceptible to
Just Works pairing (no authentication) regardless of LE Secure Connections
support — the association model is selected based on the IO Capability
intersection, not SC alone `[ref:bt-core-5-4]`. See §03: Pairing capability
disclosure — downgrade surface; and §05 for BIAS and KNOB attacks that
exploit this negotiation `[ref:antonioli2020bias]` `[ref:antonioli2019knob]`.

---

### HCI Command Packet

**Layer.** HCI

**Direction.** Host → Controller

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §5.4.1

```
 0               7  8      9  10         15  16             23
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |        OpCode (16 bits)           |  Parameter Total Length   |
 |   OCF (10 bits)  |  OGF (6 bits) |         (1 byte)          |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                      Parameters (variable)                     |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Field | Bits | Description |
|---|---|---|
| OCF | 0–9 | Opcode Command Field: command within the OGF group |
| OGF | 10–15 | Opcode Group Field: 0x01=Link Control, 0x02=Link Policy, 0x03=Controller/Baseband, 0x04=Informational, 0x05=Status, 0x08=LE Controller, 0x3F=Vendor Specific |
| Parameter Total Length | 16–23 | Byte length of the Parameters field |
| Parameters | variable | Command-specific |

OGF 0x3F (Vendor Specific) commands are manufacturer-defined. Their
presence on an HCI sniff indicates the host is exercising non-standard
controller features — a controller fingerprinting signal. The command
`HCI_Read_Local_Version_Information` (OGF=0x04, OCF=0x0001) returns the
HCI version, HCI revision, LMP/LL version, manufacturer name (Company ID,
16-bit), and LMP/LL subversion — a full vendor and firmware identity
disclosure via HCI.

---

### HCI Event Packet

**Layer.** HCI

**Direction.** Controller → Host

**Spec reference.** `[ref:bt-core-5-4]` Vol 2 Part E §5.4.4

```
 0               7  8              15  16             23
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |   Event Code   |  Parameter Tot.  |  Parameters... |
 |   (1 byte)     |  Length (1 byte) |  (variable)    |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

Key event codes: `0x02` = Inquiry Result (contains BD_ADDR + Class of
Device), `0x03` = Connection Complete, `0x05` = Disconnection Complete,
`0x1B` = Max Slots Change, `0x3E` = LE Meta Event (subevent byte
distinguishes LE-specific events; e.g., subevent `0x02` = LE Advertising
Report). Vendor-specific events use code `0xFF`.

The LE Advertising Report subevent (`0x3E` / `0x02`) carries the same
fields as the over-the-air AdvA plus the RSSI measured by the controller:

| Field | Bytes | Description |
|---|---|---|
| Num\_Reports | 1 | Number of advertising reports in this event |
| Event\_Type | 1 | ADV\_IND, ADV\_DIRECT\_IND, ADV\_SCAN\_IND, ADV\_NONCONN\_IND, SCAN\_RSP |
| Address\_Type | 1 | 0x00=Public, 0x01=Random, 0x02=Public Identity, 0x03=Random Identity |
| Address | 6 | Advertiser address |
| Data\_Length | 1 | Length of advertising payload |
| Data | variable | AD structures (same format as AdvData) |
| RSSI | 1 | Received signal strength (twos-complement, dBm) |

**Notes.** Vendor-specific HCI events (code 0xFF) carry a vendor-defined
subevent code. Their presence and frequency can fingerprint the controller
manufacturer. BlueBorne exploited HCI-layer handling bugs in BlueZ;
BrakTooth exploited LMP-layer parsing `[ref:seri2017blueborne]`
`[ref:garbelini2021braktooth]`. Both classes of vulnerability are
ultimately rooted in PDU parsing at the HCI and LMP/LL boundaries.

---

## TODO items

- TODO: Add byte-layout diagram for LL\_ENC\_REQ / LL\_ENC\_RSP CtrData
  fields once §05 (attacks) is drafted — those fields interact directly
  with the KNOB attack `[ref:antonioli2019knob]` key-size negotiation and
  deserve a cross-reference there.
- TODO: Verify exact bit positions for the Extended Header Flags byte
  against Core 5.4 Vol 6 Part B §2.3.4.9 table (the CEAH flags byte
  ordering has historically had errata; confirm against published errata
  list before marking §02 accepted).
- TODO: Cover LE Direction Finding CTE (Constant Tone Extension) PDU
  framing in more detail when §04 (emission controls) addresses AoA/AoD
  privacy implications — the CTEInfo field in the extended header is noted
  here but the CTE packet body deserves its own subsection there.
- TODO: LL\_FEATURE\_REQ / LL\_FEATURE\_RSP feature bitmask table (which
  bits indicate LESC, LE 2M, LE Coded, Extended Advertising support) —
  relevant for §03 capability fingerprinting; defer to avoid bloating §02.
